import shutil
import os
import re

import great_expectations as gx
from great_expectations import expectations as gxe
from great_expectations import checkpoint as gxc
from great_expectations.expectations.registry import register_expectation


for env in ["POSTGRES_URL"]:
    if os.environ.get(env) is None:
        raise ValueError(f'{env} environment variable not set')
    
def setup_checkpoint_issues(context, data_source):
    # Define the data asset 
    data_asset_issues = data_source.add_table_asset(
        name='issues_labeled', table_name='issues_labeled'
    )
    
    # Define the data batch
    data_batch_issues = data_asset_issues.add_batch_definition_whole_table(
        name='Whole-Table-Batch_RepoIssues'
    )
    
    # Define the expectations on every column

    # Expectations for id
    # Unique
    id_unique_expectation = gxe.ExpectColumnValuesToBeUnique(
        column='id'
    )

    # Not null
    id_not_null_expectation = gxe.ExpectColumnValuesToNotBeNull(
        column='id'
    )

    #Expectations for key
    # Unique
    key_unique_expectation = gxe.ExpectColumnValuesToBeUnique(
        column='key'
    )

    # Not null
    key_not_null_expectation = gxe.ExpectColumnValuesToNotBeNull(
        column='key'
    )
    
    # Expectations for summary
    # No non-english characters
    summary_no_non_english_expectation = gxe.ExpectColumnValuesToMatchRegex(
    column='summary',
    regex=r"^[a-zA-Z0-9\s!@#$%^&*()_+\-=\[\]{};:'\",.<>?/\\|~`]*$"
    )
    # No stack trace
    summary_no_stack_trace_expectation = gxe.ExpectColumnValuesToNotMatchRegex(
        column='summary',
        regex=r"(Exception|Error|Caused by:|^\s+at\s+[\w\.]+\([^)]*\)|\s+\.\.\. \d+ more).*"
    )
    # No contractions
    summary_no_contractions_expectation = gxe.ExpectColumnValuesToNotMatchRegexList(
        column='summary',
        regex_list=[
            r'I\'m\b', r'\w+\'ll\b', r'\w+n\'t\b',
            r'\w+\'d\b', r'\w+\'ve\b', r'\w+\'re\b', r'\w+\'t\b'
        ]
    )
    # No links
    summary_no_links_expectation = gxe.ExpectColumnValuesToNotMatchRegex(
        column='summary',
        regex=r"http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+"
    )
    # No markdown embeddings
    summary_no_markdown_expectation = gxe.ExpectColumnValuesToNotMatchRegex(
        column='summary',
        regex=r'\[.*\]\(.*\)|^#{1,6} .*'
    )
    # No HTML-embeddings
    summary_no_html_embedding_expectation = gxe.ExpectColumnValuesToNotMatchRegex(
        column='summary',
        regex=r"<.*?>"
    )
    # No code snippets
    summary_no_code_snippets_expectation = gxe.ExpectColumnValuesToNotMatchRegex(
        column='summary',
        regex = (
        r"/\*.*?\*/"  # Multi-line comments
        r"//.*"      # Single-line comments
        r"import .*?;"  # Imports
        r"public class.*?\{"  # Class definitions
        r"System\.out.*?;"  # Debugging output
        r"[{}\[\]()]"  # Braces and brackets
        r"\s+"  # Extra whitespace
        r"\{([a-zA-Z]+):?[^\}]*\}.*?\{\1\}"  # Repeated code snippets
        )
    )

    # Not null
    summary_not_null_expectation = gxe.ExpectColumnValuesToNotBeNull(
        column='summary'
    )

    # Expectations for description
     # No non-english characters
    description_no_non_english_expectation = gxe.ExpectColumnValuesToMatchRegex(
        column='description',
        regex=r"^[a-zA-Z0-9\s!@#$%^&*()_+\-=\[\]{};:'\",.<>?/\\|~`]*$"
    )
    # No stack trace
    description_no_stack_trace_expectation = gxe.ExpectColumnValuesToNotMatchRegex(
        column='description',
        regex=r"(Exception|Error|Caused by:|^\s+at\s+[\w\.]+\([^)]*\)|\s+\.\.\. \d+ more).*"
    )
    # No contractions
    description_no_contractions_expectation = gxe.ExpectColumnValuesToNotMatchRegexList(
        column='description',
        regex_list=[
            r'I\'m\b', r'\w+\'ll\b', r'\w+n\'t\b',
            r'\w+\'d\b', r'\w+\'ve\b', r'\w+\'re\b', r'\w+\'t\b'
        ]
    )
    
    # No links
    description_no_links_expectation = gxe.ExpectColumnValuesToNotMatchRegex(
        column='description',
        regex=r"http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+"
    )
    
    # No markdown embeddings
    description_no_markdown_expectation = gxe.ExpectColumnValuesToNotMatchRegex(
        column='description',
        regex=r'\[.*\]\(.*\)|^#{1,6} .*'
    )

    # No HTML-embeddings
    description_no_html_embedding_expectation = gxe.ExpectColumnValuesToNotMatchRegex(
        column='description',
        regex=r'&lt;[a-zA-Z][a-zA-Z0-9\-]*[^/&gt;]*/?&gt;|<!--[a-zA-Z][a-zA-Z0-9\-]*-->'
    )

    # No code snippets
    description_no_code_snippets_expectation = gxe.ExpectColumnValuesToNotMatchRegex(
        column='description',
        regex = (
        r"/\*.*?\*/"  # Multi-line comments
        r"//.*"      # Single-line comments
        r"import .*?;"  # Imports
        r"public class.*?\{"  # Class definitions
        r"System\.out.*?;"  # Debugging output
        r"[{}\[\]()]"  # Braces and brackets
        r"\s+"  # Extra whitespace
        r"\{([a-zA-Z]+):?[^\}]*\}.*?\{\1\}"  # Repeated code snippets
        )
    )

    # No length of description under threshold
    description_length_above_threshold_expectation = gxe.ExpectColumnValueLengthsToBeBetween(
        column='description',
        min_value=10
    )
    

    # Not null
    description_not_null_expectation = gxe.ExpectColumnValuesToNotBeNull(
        column='description'
    )


    # Create the suite
    suite = gx.ExpectationSuite(name='Issues_Suite')
    suite.add_expectation(id_unique_expectation)
    suite.add_expectation(id_not_null_expectation)
    
    suite.add_expectation(key_unique_expectation)
    suite.add_expectation(key_not_null_expectation)

    suite.add_expectation(summary_no_non_english_expectation)
    suite.add_expectation(summary_no_stack_trace_expectation)
    suite.add_expectation(summary_no_contractions_expectation)
    suite.add_expectation(summary_no_links_expectation)
    suite.add_expectation(summary_no_markdown_expectation)
    suite.add_expectation(summary_no_html_embedding_expectation)
    suite.add_expectation(summary_no_code_snippets_expectation)
    suite.add_expectation(summary_not_null_expectation)
    
    suite.add_expectation(description_no_non_english_expectation)
    suite.add_expectation(description_no_stack_trace_expectation)
    suite.add_expectation(description_no_contractions_expectation)
    suite.add_expectation(description_no_links_expectation)
    suite.add_expectation(description_no_markdown_expectation)
    suite.add_expectation(description_no_html_embedding_expectation)
    suite.add_expectation(description_no_code_snippets_expectation)
    suite.add_expectation(description_length_above_threshold_expectation)
    suite.add_expectation(description_not_null_expectation)
    context.suites.add(suite)



    # Create the validation definition
    validation_definition = gx.ValidationDefinition(
        data=data_batch_issues,
        suite=suite,
        name='repo_issues_validation'
    )

    # Add the validation definition to the context
    context.validation_definitions.add(validation_definition)

    # Create a checkpoint
    checkpoint_repo_issues = gxc.checkpoint.Checkpoint(
        name='issues-checkpoint',
        validation_definitions=[
            validation_definition
        ],
        actions=[],
        result_format='SUMMARY'
    )

    # Add the checkpoint to the context
    context.checkpoints.add(checkpoint_repo_issues)

    # Return the context
    return context

def setup_validation_suite():
    # Create a new context
    context = gx.get_context()

    # Define the data source
    connection_string = os.environ.get('POSTGRES_URL', None)
    print(f"Connection string: {connection_string}")
    

    data_source = context.data_sources.add_postgres(
        name='issues',
        connection_string=connection_string
    )

    # Setup the checkpoints 
    context = setup_checkpoint_issues(context, data_source)
    return context

def main():
    
    if not os.path.exists('gx'):
        context = setup_validation_suite()
    else:
        context = gx.get_context()
# List of checkpoint names to run
    checkpoint_names = [
        'issues-checkpoint',
    ]

    # Run each checkpoint and track results
    all_success = True
    for checkpoint_name in checkpoint_names:
        print(f"Running checkpoint: {checkpoint_name}")
        try:
            checkpoint = context.checkpoints.get(checkpoint_name)
            result = checkpoint.run()
            print(f"Result for {checkpoint_name}: {result}")
            if not result.success:
                print(f"Checkpoint {checkpoint_name} failed.")
                all_success = False
        except Exception as e:
            print(f"Error running checkpoint {checkpoint_name}: {e}")
            all_success = False

    # Raise an exception if any checkpoint fails
    if not all_success:
        raise Exception("One or more checkpoints failed.")

if __name__ == '__main__':
    main()