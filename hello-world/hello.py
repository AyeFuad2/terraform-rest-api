import json

def handler(event, context):
    response_message = 'Hello, World!'

    # Check if the request includes a Name query parameter
    if event.get('queryStringParameters') and event['queryStringParameters'].get('Name'):
        response_message = 'Hello, ' + event['queryStringParameters']['Name'] + '!'

    return {
        'statusCode': 200,
        'headers': {
            'Content-Type': 'application/json'
        },
        'body': json.dumps({
            'message': response_message
        })
    }
