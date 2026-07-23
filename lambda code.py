import boto3

ec2 = boto3.client('ec2')
sns = boto3.client('sns')

# Updated Configuration Details
INSTANCE_IDS = ['i-019e7fc8a163a82f5']
SNS_TOPIC_ARN = 'arn:aws:sns:ap-south-1:535343041354:EC2-StartStop-Notifications'

def lambda_handler(event, context):
    # Read action from event trigger ('start' or 'stop')
    action = event.get('action', 'start')
    
    try:
        if action == 'start':
            ec2.start_instances(InstanceIds=INSTANCE_IDS)
            status_msg = f"EC2 Instance {INSTANCE_IDS[0]} has been STARTED successfully."
            email_subject = "EC2 Auto-Start Notification"
            
        elif action == 'stop':
            ec2.stop_instances(InstanceIds=INSTANCE_IDS)
            status_msg = f"EC2 Instance {INSTANCE_IDS[0]} has been STOPPED successfully."
            email_subject = "EC2 Auto-Stop Notification"
            
        else:
            return {'statusCode': 400, 'body': 'Invalid action parameter in event.'}

        # Send Email via SNS
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject=email_subject,
            Message=status_msg
        )

        return {
            'statusCode': 200,
            'body': status_msg
        }

    except Exception as e:
        error_msg = f"Failed to execute {action} for instance {INSTANCE_IDS[0]}. Error: {str(e)}"
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject="EC2 Management Error",
            Message=error_msg
        )
        raise e