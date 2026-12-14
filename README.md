
# Mini Cloud Library

A cloud-based digital library built using AWS services. Users can view available books, search for books, and download PDF files through a simple website.

## Technologies Used

- AWS S3 – Stores PDF books and cover images.
- AWS Lambda – Handles book listing, searching, and downloading.
- Amazon API Gateway – Exposes REST API endpoints.
- Amazon CloudWatch – Monitors Lambda execution logs.
- Python – Backend development using Boto3.
- HTML, CSS, JavaScript – Frontend development.

## Project Structure

mini-cloud-library/
- backend/
  - lambda_function.py
- frontend/
  - index.html
  - style.css
  - script.js
- .gitignore
- README.md

## Features

1. List Books – Displays all available books.
2. Search Book – Searches books by title.
3. Download Book – Generates temporary download links for PDF files.
4. Book Covers – Displays book cover images from S3.
5. Cloud Monitoring – Uses CloudWatch for Lambda logs.

## AWS Services Architecture

Website → API Gateway → AWS Lambda → Amazon S3

CloudWatch collects Lambda execution logs.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /books | List all books |
| GET | /search?keyword=python | Search books |
| GET | /download?book_id=python-tutorial | Download a book |

## How to Run the Frontend

1. Clone or download this repository.
2. Open the frontend folder in VS Code.
3. Open index.html using Live Server.
4. The website connects to the deployed AWS API Gateway.

## Project Status

Completed – Book listing, searching, and downloading tested successfully.


## Project Screenshots

### 1. Homepage

![Mini Cloud Library Homepage](screenshots/homepage.png)

### 2. Search Book

![Search Book](screenshots/search-book.png)
