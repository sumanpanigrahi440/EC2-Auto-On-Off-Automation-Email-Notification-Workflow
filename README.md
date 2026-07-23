# EC2 Instance Auto-On-Off Automation & Email Notification Workflow

A robust, serverless AWS solution designed to automatically start and stop Amazon EC2 instances on a predefined schedule while sending real-time execution status notifications via Amazon SNS to an email address (Gmail).

---

## 📌 Project Overview

Non-production AWS resources (Development, Staging, Testing) often run 24/7 unnecessarily, leading to high cloud operating costs. This project implements a **FinOps best practice** by automating the start and stop lifecycle of EC2 instances using EventBridge Scheduler, AWS Lambda (Python), IAM, and Amazon SNS.

### 🌟 Key Features
- **Automated Scheduling:** Precise time-based start and stop execution using cron expressions in EventBridge Scheduler.
- **Serverless & Event-Driven:** Lightweight Python script hosted on AWS Lambda with dynamic payload handling.
- **Real-Time Email Alerts:** Instant notifications delivered via Amazon SNS to keep administrators updated.
- **Least Privilege Security:** Granular IAM policy ensuring Lambda has access *only* to specified EC2 and SNS resources.

---

## 🏗️ Architecture & Workflow

1. **Amazon EventBridge Scheduler:** Sends a JSON payload (e.g., `{"action": "start"}` or `{"action": "stop"}`) to Lambda at scheduled intervals.
2. **AWS Lambda (`EC2-Auto-Manager`):** Parses the incoming event payload, interacts with Boto3 SDK to start/stop the EC2 instance, and triggers the SNS notification.
3. **Amazon EC2 (`auto-on-off-server`):** Changes instance state based on the Lambda function execution.
4. **Amazon SNS & Gmail:** Delivers formatted email alerts to subscribed recipients upon successful execution.

---

## 🛠️ AWS Resource Configurations

| Service | Resource Name / ID | ARN / Details |
| :--- | :--- | :--- |
| **Amazon EC2** | `auto-on-off-server` | `i-019e7fc8a163a82f5` |
| **Amazon SNS Topic** | `EC2-StartStop-Notifications` | `arn:aws:sns:ap-south-1:535343041354:EC2-StartStop-Notifications` |
| **IAM Policy** | `EC2StartStopPolicy` | `arn:aws:iam::535343041354:policy/EC2StartStopPolicy` |
| **AWS Lambda** | `EC2-Auto-Manager` | `arn:aws:lambda:ap-south-1:535343041354:function:EC2-Auto-Manager` |
| **EventBridge Schedule** | `Start-EC2-Schedule` | `arn:aws:scheduler:ap-south-1:535343041354:schedule/default/Start-EC2-Schedule` |

---

## 🐍 Lambda Function Code (`lambda_function.py`)

```python
import boto3

def lambda_handler(event, context):
    ec2 = boto3.client('ec2')
    sns = boto3.client('sns')

    # Get action from EventBridge schedule payload ('start' or 'stop')
    action = event.get('action', 'start')
    
    # Resource configurations
    instance_ids = ['i-019e7fc8a163a82f5'] 
    topic_arn = 'arn:aws:sns:ap-south-1:535343041354:EC2-StartStop-Notifications'

    if action == 'start':
        ec2.start_instances(InstanceIds=instance_ids)
        message = f"EC2 Instance auto-on-off-server ({instance_ids[0]}) successfully STARTED."
    elif action == 'stop':
        ec2.stop_instances(InstanceIds=instance_ids)
        message = f"EC2 Instance auto-on-off-server ({instance_ids[0]}) successfully STOPPED."
    else:
        message = "Invalid action specified."
        return {'statusCode': 400, 'body': message}

    # Publish notification to Amazon SNS
    sns.publish(
        TopicArn=topic_arn,
        Subject=f"EC2 Instance {action.upper()} Notification",
        Message=message
    )

    return {
        'statusCode': 200,
        'body': message
    }
```

---

## 🔐 IAM Policy Permissions (`EC2StartStopPolicy`)

Ensure your Lambda execution role is attached to a policy with the following JSON structure:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "ec2:StartInstances",
                "ec2:StopInstances",
                "ec2:DescribeInstances"
            ],
            "Resource": "arn:aws:ec2:ap-south-1:535343041354:instance/i-019e7fc8a163a82f5"
        },
        {
            "Effect": "Allow",
            "Action": [
                "sns:Publish"
            ],
            "Resource": "arn:aws:sns:ap-south-1:535343041354:EC2-StartStop-Notifications"
        }
    ]
}
```

---

## ⏰ Schedule Configurations (Cron Expression Examples)

### 1. Start Schedule (e.g., 9:45 PM IST)
- **Schedule Name:** `Start-EC2-Schedule`
- **Cron Expression:** `cron(45 21 * * ? *)`
- **Target:** AWS Lambda (`EC2-Auto-Manager`)
- **Payload (JSON):**
  ```json
  {
    "action": "start"
  }
  ```

### 2. Stop Schedule (e.g., 9:47 PM IST)
- **Schedule Name:** `Stop-EC2-Schedule`
- **Cron Expression:** `cron(47 21 * * ? *)`
- **Target:** AWS Lambda (`EC2-Auto-Manager`)
- **Payload (JSON):**
  ```json
  {
    "action": "stop"
  }
  ```

---

## 🚀 How to Deploy

1. **Create SNS Topic:** Create a Standard SNS Topic named `EC2-StartStop-Notifications` and subscribe your Gmail address. Confirm the subscription link sent to your email.
2. **Create IAM Policy & Role:** Create policy `EC2StartStopPolicy` and attach it to an IAM Role for Lambda.
3. **Create Lambda Function:** Create `EC2-Auto-Manager` using Python 3.8+ runtime, attach the IAM role, and deploy the code provided above.
4. **Create EventBridge Schedules:** Create two schedules in EventBridge Scheduler using cron expressions with target `AWS Lambda` and specify corresponding payloads (`start` / `stop`).

---

## ✅ Results & Verification

- **Automated Lifecycle:** Server state toggles automatically between **Running** and **Stopped** at target times.
- **Notification Inbox:** Receive instant subject-driven notification emails in Gmail:
  - 📧 `EC2 Instance START Notification`
  - 📧 `EC2 Instance STOP Notification`
