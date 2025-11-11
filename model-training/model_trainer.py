import os
import typing
import datasets
import psycopg2
import torch
import torchmetrics
import transformers
import mlflow
from sklearn.metrics import f1_score, roc_auc_score

# Model and training parameters
MODEL_NAME = 'google/bert_uncased_L-2_H-128_A-2'
accuracy_metric = torchmetrics.Accuracy(task='binary', threshold=0.5)
LEARNING_RATE = 1e-5
BATCH_SIZE = 16
EPOCHS = 1

for env in ["POSTGRES_URL", "MLFLOW_TRACKING_URL", "MLFLOW_MODEL_NAME"]:
    if os.environ.get(env) is None:
        raise ValueError(f'{env} environment variable not set')


# The Issue class is a simple data class that holds the summary, description, and has_ADD fields of an issue.

class Issue:
    __slots__ = ('summary', 'description', 'has_ADD')

    def __init__(self, summary: str, description: str, has_ADD: bool):
        self.summary = summary
        self.description = description
        self.has_ADD = has_ADD

# The load_data_from_db function connects to a PostgreSQL database and retrieves all issues with a non-null has_ADD field.
def load_data_from_db(connection_string: str | None = None) -> list[Issue]:
    return list(_load_data_from_db_helper(connection_string))


# The _load_data_from_db_helper function is a generator that connects to a PostgreSQL database and retrieves all issues with a non-null has_ADD field.
def _load_data_from_db_helper(connection_string: str | None = None) -> typing.Iterator[Issue]:
    if connection_string is None:
        connection_string = "postgresql://postgres:my-secret-pw@localhost:5432/issues"
    if connection_string is None:
        raise ValueError('No connection string provided')
    
    print(f'Connecting to {connection_string}')
    print('THE URL FOR MLFLOW IS:', os.getenv('MLFLOW_TRACKING_URL'))
    print('THE URL FOR POSTGRES IS:', os.getenv('POSTGRES_URL'))
    print('THE MODEL NAME IS:', os.getenv('MLFLOW_MODEL_NAME'))
    with psycopg2.connect(connection_string) as conn:
        with conn.cursor() as cursor:
            # We only use reviews with has_add is true or false, but not null.
            cursor.execute("SELECT summary, description, has_ADD FROM issues WHERE has_ADD = TRUE OR has_ADD = FALSE;")
            for summary, description, has_ADD in cursor.fetchall():
                # Note that we use a threshold to get Boolean ratings
                yield Issue(summary, description, has_ADD)

# The load_model function loads a pre-trained BERT model and tokenizer from the Hugging Face model hub.
def load_model(model_name: str):
    tokenizer = transformers.AutoTokenizer.from_pretrained(model_name)
    model = transformers.AutoModelForSequenceClassification.from_pretrained(
        model_name,
        num_labels=1,
        problem_type='multi_label_classification',
    )
    return tokenizer, model

# The tokenize_issues function tokenizes a list of issues using a tokenizer and returns a Hugging Face Dataset object.
def tokenize_issues(issues: list[Issue], tokenizer):
    tokenized = [
        tokenizer(
            f'{issue.summary}. {issue.description}',
            padding='max_length',
            max_length=512,
            truncation=True,
            add_special_tokens=True
        )
        for issue in issues
    ]
    # BERT expects its inputs to be dictionaries
    combined = [
        {'label': [issue.has_ADD == True]} | text
        for text, issue in zip(tokenized, issues)
    ]
    return datasets.Dataset.from_list(combined)

# The predict function takes a model and a dataset and returns the model's predictions.
def predict(model, dataset):
    device = torch.device("cpu") # force CPU (in case GPU is default)
    model = model.to(device)
    with torch.no_grad():
        inputs_ids = torch.tensor(dataset['input_ids']).to(device)
        attention_masks = torch.tensor(dataset['attention_mask']).to(device)
        token_type_ids = torch.tensor(dataset['token_type_ids']).to(device)
        out = model(input_ids=inputs_ids,
                    attention_mask=attention_masks,
                    token_type_ids=token_type_ids)
        probabilities = torch.nn.functional.sigmoid(out.logits)
        predictions = probabilities.round()
        return predictions

# The get_labels_from_dataset function extracts the labels from a Hugging Face Dataset object.
def get_labels_from_dataset(dataset):
    return torch.tensor(dataset['label'], dtype=torch.float)

# The evaluate_model function computes the loss, accuracy, F1 score, and AUC of a model's predictions.
def evaluate_model(predictions, ground_truths):
    binary_predictions = predictions.round()
    loss = torch.nn.functional.binary_cross_entropy(predictions, ground_truths).item()
    accuracy = accuracy_metric(predictions, ground_truths).item()
    # Compute the f1 score and AUC
    f1score = f1_score(ground_truths.cpu().numpy(), binary_predictions.cpu().numpy())
    # Compute AUC
    auc = roc_auc_score(ground_truths.cpu().numpy(), predictions.cpu().numpy())

    return {'loss': loss, 'accuracy': accuracy, 'F1': f1score, 'AUC': auc}

# The split_dataset function splits a dataset into training, validation, and test sets.
def split_dataset(dataset, *, test_size=0.1, val_size=0.1):
    train_size= 1 - test_size - val_size
    mapping = dataset.train_test_split(train_size=train_size)
    train, remainder = mapping['train'], mapping['test']
    frac = val_size / (test_size + val_size)
    mapping = remainder.train_test_split(frac)
    val, test = mapping['train'], mapping['test']
    return train, val, test

# The get_training_params function returns the training parameters for the model.
def get_training_params():
    args = transformers.TrainingArguments(
        output_dir='./training_logs',
        save_strategy='epoch',
        load_best_model_at_end=True,
        eval_strategy='epoch',
    )
    args = args.set_training(
        learning_rate=LEARNING_RATE,
        batch_size=BATCH_SIZE,
        num_epochs=EPOCHS

    )
    return args    

# The compute_metrics function computes the metrics of a model's predictions.
def compute_metrics(eval_pred: transformers.EvalPrediction):
    # This function is passed as a callback to the trainer.
    # The trainer calls this function to evaluate
    # performance on the validation set.
    with torch.no_grad():
        truth = torch.from_numpy(eval_pred.label_ids)
        predictions = torch.from_numpy(eval_pred.predictions)
        predictions = torch.nn.functional.sigmoid(predictions)
        return evaluate_model(predictions, truth)

# The train_model function trains a model on a training dataset and evaluates it on a validation dataset.
def train_model(model, training_data, validation_data, training_args):
    trainer = transformers.Trainer(
        model=model,
        args=training_args,
        train_dataset=training_data,
        eval_dataset=validation_data,
        compute_metrics=compute_metrics,
    )
    trainer.train()

# The main function trains a model on a dataset of issues and logs the results to MLflow.
def main():
    mlflow.set_tracking_uri(os.getenv('MLFLOW_TRACKING_URL'))
    with mlflow.start_run():
        mlflow.autolog()
        print('Loading model')
        # Load the model and tokenizer
        tokenizer, model = load_model(MODEL_NAME)
        print('Loading data')
        # Load the data
        issues = list(load_data_from_db(connection_string=os.getenv('POSTGRES_URL')))
        print('Tokenizing')
        # Tokenize the issues
        data = tokenize_issues(issues, tokenizer)
        print('Splitting')
        # Split the data
        train, val, test = split_dataset(data)
        print('Training')
        # Train the model
        training_args = get_training_params()
        train_model(model, train, val, training_args)
        print('Predicting')
        # Predict on the test set
        predictions = predict(model, test)
        print('Evaluating')
        # Evaluate the model
        truth = get_labels_from_dataset(test)
        result = evaluate_model(predictions, truth)
        print(result)
        # Log the results to MLflow
        for key, value in result.items():
            mlflow.log_metric(f'test_{key}', value)
        model_info = mlflow.pytorch.log_model(
            model,
            artifact_path='trained-model',
            registered_model_name=os.getenv('MLFLOW_MODEL_NAME')
        )
        mlflow.log_artifacts('./training_logs', artifact_path='training_logs')
        # Retrieve the model version
        client = mlflow.tracking.MlflowClient()
        model_version = client.get_latest_versions(
            name=os.getenv('MLFLOW_MODEL_NAME'),
            stages=["None"]
        )[-1].version

        # Set the champion model
        client.set_registered_model_alias(
            name=os.getenv('MLFLOW_MODEL_NAME'),
            alias="champion",
            version=model_version
        )
        print(model_info.model_uri)
        print('Done')

if __name__ == '__main__':
    main()