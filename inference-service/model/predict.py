"""
This module contains the predictIssue function, which is responsible for making predictions on issues.
"""

import torch
import mlflow
import transformers
import psycopg2
import os
from prometheus_client import Counter, Summary
import time

SAMPLES_METRIC = Counter(
    "model_prediction_samples_total",
    "Number of samples for which the model has to make predictions"
)

HAS_ADD_METRIC = Counter(
    "model_prediction_has_ADD_total",
    "Number of samples for which the model has predicted ADD"
)

PREDICTION_DURATION = Summary(
    'model_prediction_duration_seconds',
    'Time taken to make predictions in predictIssue',
)

mlflow.set_tracking_uri(os.getenv('MLFLOW_TRACKING_URL'))
tokenizer = transformers.AutoTokenizer.from_pretrained('google/bert_uncased_L-2_H-128_A-2')

class Issue:
    __slots__ = ('id', 'key', 'summary', 'description')
    def __init__(self, id: str, key: str, summary: str, description: str):
        self.id = id
        self.key = key
        self.summary = summary
        self.description = description

def tokenize_issue(issue: Issue, tokenizer):
    tokenized = tokenizer(
        f'{issue.summary}. {issue.description}',
        padding='max_length',
        max_length=512,
        truncation=True,
        add_special_tokens=True
    )
    return tokenized
    
def predict_one(model, dataset):
    device = torch.device("cpu")  # Force CPU (in case GPU is default)
    model = model.to(device)
    with torch.no_grad():
        input_ids = torch.tensor([dataset['input_ids']]).to(device)
        attention_mask = torch.tensor([dataset['attention_mask']]).to(device)
        token_type_ids = (
            torch.tensor([dataset['token_type_ids']]).to(device)
            if 'token_type_ids' in dataset
            else None
        )
        
        if token_type_ids is not None:
            out = model(
                input_ids=input_ids,
                attention_mask=attention_mask,
                token_type_ids=token_type_ids,
            )
        else:
            out = model(
                input_ids=input_ids,
                attention_mask=attention_mask,
            )
        
        probabilities = torch.nn.functional.sigmoid(out.logits)
        prediction = probabilities.round()
        return prediction


def save_in_db(issue, prediction):
    if prediction == 1:
        prediction = True
    else:
        prediction = False
    # connect to db
    connection_string = os.getenv('POSTGRES_URL')
    print(connection_string)
    with psycopg2.connect(connection_string) as conn:
        with conn.cursor() as cursor:
            #first check if the issue is already in the db
            cursor.execute("SELECT * FROM issues_labeled WHERE id = %s;", (issue.id,))
            if cursor.fetchone():
                #if it is, update the prediction
                cursor.execute("UPDATE issues_labeled SET has_ADD = %s WHERE id = %s;", (prediction, issue.id))
            else:
                cursor.execute("INSERT INTO issues_labeled (id, key, summary, description, has_ADD) VALUES (%s, %s, %s, %s, %s);", (issue.id, issue.key, issue.summary, issue.description, prediction))
            conn.commit()

def predictIssue(issue):
    try:
        model = mlflow.pytorch.load_model(f"models:/{os.getenv('MLFLOW_MODEL_NAME')}@champion")
        issue = Issue(issue['id'], issue['key'], issue['fields']['summary'], issue['fields']['description'])
        tokenized = tokenize_issue(issue, tokenizer)
        start_time = time.time()
        prediction = predict_one(model, tokenized)
        PREDICTION_DURATION.observe(time.time() - start_time)
        SAMPLES_METRIC.inc()
        if prediction == 1:
            HAS_ADD_METRIC.inc()
        save_in_db(issue, prediction)
        return prediction
    except Exception as e:
        return {"error": str(e)}
