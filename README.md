# Mini Cloud Library

A serverless digital library on AWS. Users can browse PDF books with cover images, search by title and download them through temporary links.

## Objective

To build a digital library without managing servers, using Amazon S3 for storage, AWS Lambda for logic and Amazon API Gateway for the API, while keeping the files in a private bucket.

## AWS Services Used

| Service | Purpose |
|---|---|
| Amazon S3 | Stores PDF books (`books/`) and cover images (`covers/`) |
| AWS Lambda | Lists, searches and generates download links (Python, Boto3) |
| Amazon API Gateway | HTTP API exposing the three endpoints |
| AWS IAM | Grants Lambda the permissions it needs |
| Amazon CloudWatch | Stores Lambda logs |

**Frontend:** HTML, CSS, JavaScript

## Architecture

```mermaid
flowchart LR
    U[Browser<br>HTML, CSS, JS] -->|GET request| A[API Gateway]
    A --> L[AWS Lambda]
    L -->|list and check objects| S[(Private S3 bucket)]
    L -->|logs| C[CloudWatch]
    L -->|pre-signed URL in JSON| U
    U -->|download file| S
```

### Workflow

1. The page calls `GET /books`.
2. Lambda lists the PDFs under `books/` and looks for a matching image in `covers/`.
3. Lambda returns titles and temporary cover URLs.
4. A search calls `GET /search`, which matches the keyword against titles and filenames, ignoring case.
5. On download, Lambda confirms that the book ID exists and returns a pre-signed URL.
6. The browser downloads the PDF directly from S3.

## API Endpoints

| Method | Endpoint | Description | Errors |
|---|---|---|---|
| GET | `/books` | List all books | 500 |
| GET | `/search?keyword=python` | Search books | 400 if keyword is empty |
| GET | `/download?book_id=python-tutorial` | Get a download link | 400 if ID is missing, 404 if not found |

## Features

- Book list built directly from S3, so new uploads appear without code changes
- Paginated S3 listing
- Cover images matched to books by filename
- Search by title or filename
- Download links that expire after **5 minutes** (cover links after 1 hour)
- PDFs download as attachments with their original filenames

## Project Structure

```text
mini-cloud-library/
├── backend/
│   └── lambda_function.py
├── frontend/
│   ├── index.html
│   ├── script.js
│   └── style.css
├── screenshots/
├── .gitignore
└── README.md
```

## Implementation Steps

1. Created an S3 bucket with `books/` and `covers/` prefixes.
2. Created an IAM role for the Lambda function.
3. Wrote the Lambda function in Python using Boto3.
4. Created API Gateway routes and connected them to Lambda.
5. Configured CORS.
6. Built the frontend and connected it to the API.
7. Tested listing, searching and downloading, and checked logs in CloudWatch.

## Screenshots

### Homepage
![Homepage](screenshots/homepage.png)

### Search
![Search Book](screenshots/search-book.png)

<!-- Add these screenshots, then remove the comment markers around the lines below.
![S3 bucket folders](screenshots/s3-bucket.png)
![S3 Block Public Access](screenshots/s3-block-public-access.png)
![Lambda function](screenshots/lambda-function.png)
![IAM policy](screenshots/iam-policy.png)
![API Gateway routes](screenshots/api-routes.png)
![CORS settings](screenshots/cors.png)
![CloudWatch logs](screenshots/cloudwatch-logs.png)
![Download result](screenshots/download.png)
-->

## How to Run or Deploy

**Prerequisites:** AWS account, Git and a browser (VS Code with Live Server is convenient).

1. Clone the repository:
   ```bash
   git clone https://github.com/ShraddhaVShinde/mini-cloud-library.git
   ```
2. Create an S3 bucket with **Block Public Access** turned on.
3. Upload PDFs to `books/`. Name each cover after the book ID: `books/Python_Tutorial.pdf` matches `covers/python-tutorial.jpg` (`.jpeg` and `.png` also work).
4. Create a Python 3 Lambda function with the code in `backend/lambda_function.py`.
5. Set `BUCKET_NAME` in the code to your bucket name.
6. Attach the IAM permissions shown below.
7. Create an HTTP API with `GET /books`, `GET /search` and `GET /download`, each integrated with the function.
8. Configure CORS for your frontend's origin.
9. Set `API_BASE_URL` in `frontend/script.js`.
10. Open `frontend/index.html` with Live Server.

## Security

### Least-privilege IAM policy

Replace `YOUR_BUCKET_NAME`, and also attach the AWS managed policy `AWSLambdaBasicExecutionRole` for logging.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::YOUR_BUCKET_NAME"
    },
    {
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": [
        "arn:aws:s3:::YOUR_BUCKET_NAME/books/*",
        "arn:aws:s3:::YOUR_BUCKET_NAME/covers/*"
      ]
    }
  ]
}
```

### Practices and limitations

- Lambda uses an IAM role, so no access keys are stored in the code.
- The bucket should stay private; files are shared through pre-signed URLs.
- The API has **no user authentication**, so anyone with the API URL can request a download link.
- The Lambda response allows all origins (`*`). Restrict this to the frontend's domain in production.
- Security Groups do not apply, as the project has no EC2 instances or VPC resources.

## Key Learnings

- Connecting API Gateway, Lambda and S3
- Sharing private files with pre-signed URLs
- Scoping IAM permissions
- Handling CORS between a browser and an API
- Returning suitable HTTP status codes and reading CloudWatch logs

## Future Improvements

- User sign-in with Amazon Cognito
- API throttling
- Book metadata in DynamoDB, to search by author or category and avoid listing S3 on every request
- Hosting the frontend with S3 and CloudFront
