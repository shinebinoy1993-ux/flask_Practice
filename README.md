# Student Registration System – CI/CD Implementation

A Flask-based Student Registration System with MongoDB integration, automated testing, Docker containerization, and continuous deployment to AWS using GitHub Actions.

## 1. Application Features

- List all students on the home page.
- Add new student records.
- Update existing student details.
- Delete student records with confirmation.
- Responsive user interface using Bootstrap 5.
- Health-check endpoint at `/health` for deployment verification.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Backend | Python 3.12, Flask |
| Database | MongoDB |
| Frontend | HTML, Jinja2, Bootstrap 5 |
| Testing | Pytest |
| Containerization | Docker |
| CI/CD | GitHub Actions |
| Container Registry | AWS Elastic Container Registry (ECR) |
| Cloud Platform | AWS EC2 |
| Deployment | AWS Systems Manager (SSM) |
| Notifications | Amazon Simple Email Service (SES) |
| Authentication | GitHub Actions OIDC |

## 3. CI/CD Architecture

The project implements an automated CI/CD pipeline using GitHub Actions.

**Pipeline flow:**

1. Developer pushes code to the `main` branch.
2. GitHub Actions checks out the source code.
3. Python dependencies are installed.
4. Automated Pytest test cases are executed using a MongoDB service container.
5. If tests pass, Docker builds the application image.
6. The image is tagged using the Git commit SHA.
7. The image is pushed to AWS ECR.
8. AWS Systems Manager sends deployment commands to the EC2 instance.
9. EC2 pulls the latest image and replaces the previous application container.
10. The deployment health check verifies the `/health` endpoint.
11. Amazon SES sends a success or failure notification email.

**Important:** The pipeline stops before image building and deployment if automated tests fail. The notification job runs even when an earlier stage fails.

## 4. Repository Details

**GitHub Repository:**  
https://github.com/shinebinoy1993-ux/flask_Practice

**Workflow:**  
`.github/workflows/ci-cd.yml`

**Trigger:**  
Push to the `main` branch or manual workflow dispatch.

## 5. GitHub Actions Configuration

The workflow consists of four jobs:

| Job | Responsibility |
|---|---|
| Run Flask Tests | Install dependencies and execute Pytest |
| Build and Push Docker Image | Build the Docker image and push it to AWS ECR |
| Deploy to AWS EC2 | Deploy the image through AWS Systems Manager and verify application health |
| Send CI-CD Email Notification | Send success or failure notification through Amazon SES |

### Repository Secrets

The following GitHub repository secrets are configured:

- `MONGO_URI` – MongoDB connection string.
- `SECRET_KEY` – Flask application secret key.

### Repository Variables

The following repository variables are configured:

- `AWS_REGION` – `ap-south-1`
- `AWS_ROLE_ARN` – GitHub Actions deployment IAM role ARN.
- `ECR_REPOSITORY` – `flask-student-app`

Sensitive credentials are not stored in the source code. GitHub Actions uses OpenID Connect (OIDC) to assume the AWS IAM deployment role without storing long-term AWS access keys.

## 6. AWS Infrastructure

### Amazon ECR

The Docker image is stored in the following Amazon ECR repository:

- Repository name: `flask-student-app`
- AWS Region: `ap-south-1`
- Account: `456816079764`
- Repository URI:

`456816079764.dkr.ecr.ap-south-1.amazonaws.com/flask-student-app`

Each pipeline build uses the Git commit SHA as its Docker image tag, allowing the deployed version to be traced to its source-code commit.

### Amazon EC2

The application is deployed on an Amazon Linux 2023 EC2 instance.

- Instance ID: `i-028f2c418be5d9cf1`
- Instance type: `t3.micro`
- Region: `ap-south-1`
- Application port: `5000`
- Deployment method: AWS Systems Manager Run Command.

Docker is installed and configured on the EC2 instance.

### IAM Roles and Security

The implementation uses two IAM roles:

**GitHub Actions deployment role**
- Authenticates through OIDC.
- Pushes Docker images to ECR.
- Writes application configuration to AWS Systems Manager Parameter Store.
- Executes deployment commands through SSM.

**EC2 instance role**
- Allows the EC2 instance to pull images from ECR.
- Allows retrieval of application configuration from Parameter Store.
- Supports AWS Systems Manager connectivity.

MongoDB connection details and the Flask secret key are stored as encrypted SecureString parameters:

- `/flask-cicd/MONGO_URI`
- `/flask-cicd/SECRET_KEY`

The deployment creates the application's `.env` file on the EC2 instance with restricted file permissions.

SSH access is not required for deployment.

## 7. Docker Implementation

The application is containerized using Docker.

**Docker image name:** `flask-student-app`

**Dockerfile:**

The project uses Python 3.12 Slim as its base image, installs the required Python packages, copies the application files, exposes port 5000, and starts the Flask application.

**Local Docker commands:**

Build the image:

```bash
docker build -t flask-student-app:local .
```

Run the application:

```bash
docker run -d --name flask-student-container --env-file .env -p 5001:5000 flask-student-app:local
```

Open the local application:

`http://localhost:5001`

Health check:

`http://localhost:5001/health`

## 8. Automated Testing

Pytest is used to validate the application functionality.

The test suite covers:

- Home page response.
- Adding a student.
- Updating student details.
- Deleting a student.

The CI workflow uses a MongoDB service container so tests can execute in an isolated environment.

**Local test execution:**

Start the test MongoDB container:

```bash
docker run -d --name flask-test-mongodb -p 27018:27017 mongo:7.0
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run tests:

```bash
python -m pytest -v
```

**Verified local result:** 4 tests passed.

The pipeline prevents Docker image creation and deployment when tests fail.

## 9. Deployment Verification

After deployment, the workflow checks the application health endpoint:

`http://EC2-PUBLIC-IP:5000/health`

Expected response:

```json
{
  "status": "healthy"
}
```

The deployment stage retries the health check and reports a failure if the application does not become healthy.

## 10. Email Notifications

Amazon SES is integrated into the GitHub Actions workflow.

Two notification scenarios are implemented:

**Successful pipeline**
- Success status.
- Deployed commit SHA.
- Branch name.
- ECR image tag.
- EC2 instance target.
- GitHub Actions workflow link.

**Failed pipeline**
- Failure status.
- Failed stage.
- Commit SHA and branch.
- Image tag and EC2 target.
- Pipeline execution link.

The notification job runs regardless of whether an earlier pipeline stage succeeds or fails.

## 11. CI/CD Validation Scenarios

Two scenarios were tested to validate the pipeline.

### Scenario 1 – Successful Deployment

- Restored the correct test assertion.
- Executed the pipeline through GitHub Actions.
- Verified all four jobs completed successfully.
- Confirmed the application deployment and health check.
- Received the success notification email.

### Scenario 2 – Intentional Test Failure

- Temporarily modified the home-page test with an incorrect expected value.
- Pushed the change to the `main` branch.
- Verified that the test stage failed.
- Confirmed Docker image build and deployment were skipped.
- Verified that the failure notification email was received.
- Restored the correct test assertion and pushed the passing version.

This validates the pipeline's test gate and failure notification mechanism.

## 12. Local Setup Instructions

### Prerequisites

- Python 3.12
- Git
- Docker Desktop
- MongoDB connection string
- AWS account and configured infrastructure for deployment.

### Clone the repository

```bash
git clone https://github.com/shinebinoy1993-ux/flask_Practice.git
cd flask_Practice
```

### Create a virtual environment

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure environment variables

Create a `.env` file in the project root:

```text
MONGO_URI=<your-mongodb-connection-string>
SECRET_KEY=<your-secret-key>
```

Do not commit the `.env` file to GitHub.

### Run the application

```bash
python app.py
```

Open:

`http://localhost:5000`

Health check:

`http://localhost:5000/health`

## 13. Project Structure

```text
flask_Practice/
│
├── .github/
│   └── workflows/
│       ├── ci-cd.yml
│       ├── securegate.yml
│       └── securegate-summary.yaml
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── add_student.html
│   └── update_student.html
│
├── app.py
├── requirements.txt
├── test_app.py
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

## 14. Screenshots

### Home Page

Lists all students with Edit and Delete buttons.

![Home Page](https://github.com/user-attachments/assets/a58a6a6d-4978-4769-8074-232e4d31e69d)

### Add Student

Form to add a new student.

![Add Student](https://github.com/user-attachments/assets/d65d25c3-ebb5-410a-adb1-e130ad7c5878)

### Update Student

Form pre-filled with existing student details.

![Update Student](https://github.com/user-attachments/assets/04febf01-879f-431f-ab07-abcfb993acf1)

Additional CI/CD execution, AWS deployment, health-check, and email notification evidence is maintained in the assignment evidence document.

## 15. Notes

- Ensure MongoDB is accessible through the configured connection string.
- Keep `.env` and all sensitive credentials out of source control.
- GitHub Actions uses commit SHA-based image tags for traceability.
- AWS Systems Manager is used instead of SSH for remote deployment.
- The health endpoint is used to verify successful application deployment.
- AWS resources may incur charges depending on usage and account credits.

## 16. License

MIT License