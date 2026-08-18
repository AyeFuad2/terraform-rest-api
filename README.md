# Serverless REST API on AWS with Terraform

A serverless REST API built entirely as Infrastructure as Code (IaC). Deploys an AWS Lambda function (Python) behind an API Gateway HTTP API, wires up IAM permissions and CloudWatch logging, and tears down cleanly with a single command.

**Live example response:**
```bash
curl "https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com/serverless_lambda_stage/hello?Name=Fuad"
# {"message":"Hello, Fuad!"}
```

## Architecture

```
Client
  │
  │  GET /hello?Name=Fuad
  ▼
API Gateway (HTTP API)
  │  AWS_PROXY integration
  ▼
Lambda (Python 3.13)
  │  reads event['queryStringParameters']
  ▼
JSON response ──► CloudWatch Logs (Lambda + API Gateway access logs)
```

- **API Gateway (HTTP API)** — public entry point, routes `GET /hello` to Lambda
- **Lambda** — Python function that returns a JSON greeting, personalized via a `Name` query parameter
- **IAM Role + Policy** — least-privilege execution role for the Lambda function
- **Lambda Permission** — resource-based policy allowing API Gateway to invoke the function
- **CloudWatch Log Groups** — separate log groups for Lambda execution logs and API Gateway access logs

## What this project demonstrates

- Writing and structuring Terraform configuration (providers, resources, data sources, outputs)
- Deploying a Python Lambda function packaged via `archive_file`, with `source_code_hash`-based redeploys so code changes are automatically detected and redeployed
- Wiring an API Gateway HTTP API to Lambda with an `AWS_PROXY` integration
- **Diagnosing and fixing a real 500 Internal Server Error**: API Gateway was correctly wired to Lambda (it knew *where* to send requests), but Lambda had no resource-based policy granting API Gateway permission to actually invoke it. These are two separate trust relationships in AWS — one doesn't imply the other. Fixed by adding an explicit `aws_lambda_permission` resource. When deploying through the AWS Console, this permission is added automatically; Terraform requires it explicitly — a common real-world gotcha.
- Enabling CloudWatch access logging (`$context.integrationErrorMessage`) so future integration errors are diagnosable instead of returning a generic 500
- Handling drift: importing a pre-existing CloudWatch log group (auto-created by Lambda's first invocation) into Terraform state with `terraform import`, instead of destroying and recreating it
- Full lifecycle management with `terraform init`, `plan`, `apply`, and `destroy`

## Prerequisites

- [Terraform](https://developer.hashicorp.com/terraform/install) >= 1.x
- AWS CLI, configured with valid credentials (`aws sts get-caller-identity` should succeed)

## Usage

```bash
# Clone and enter the project
git clone https://github.com/<your-username>/terraform-rest-api.git
cd terraform-rest-api

# Initialize Terraform and download the AWS provider
terraform init

# Review the plan
terraform plan

# Deploy
terraform apply

# Test the API
curl "$(terraform output -raw base_url)/hello"
curl "$(terraform output -raw base_url)/hello?Name=Fuad"

# Tear everything down — zero resources, zero ongoing cost
terraform destroy
```

## Screenshots

| Step | Result |
|---|---|
| Initial `terraform apply` — Lambda + IAM created | ![apply](screenshots/01-terraform-apply.png) |
| Direct Lambda invoke via AWS CLI | ![invoke](screenshots/02-lambda-invoke.png) |
| API Gateway wired to Lambda | ![gateway](screenshots/03-api-gateway-wired.png) |
| Hitting the public URL — 500 Internal Server Error | ![500 error](screenshots/04-500-error.png) |
| Fixed with `aws_lambda_permission` — 200 OK | ![200 ok](screenshots/05-fixed-200.png) |
| Personalized response via query parameter | ![personalized](screenshots/06-personalized.png) |
| `terraform destroy` — full teardown | ![destroy](screenshots/07-destroy.png) |

## Project structure

```
.
├── main.tf              # All Terraform resources: Lambda, IAM, API Gateway, CloudWatch
├── hello-world/
│   └── hello.py          # Lambda function handler (Python)
├── .gitignore
└── README.md
```

## Notes

This project only defines the `GET /hello` route and is intentionally minimal — built to demonstrate the core Lambda + API Gateway + IAM wiring pattern used in serverless architectures, including the permission model that trips up a lot of people the first time they try it with Terraform instead of the AWS Console.
