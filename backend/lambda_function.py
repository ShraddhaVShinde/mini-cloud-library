import json
import boto3
import re
from botocore.exceptions import ClientError

# AWS S3 connection
s3 = boto3.client("s3")

# Replace with your actual bucket name
BUCKET_NAME = "mini-cloud-library-2026"

# Common API response
def response(status_code, data):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET,OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type"
        },
        "body": json.dumps(data)
    }

# Generate a clean book ID
def generate_book_id(filename):

    original_name = filename.rsplit(".", 1)[0]

    book_id = re.sub(
        r"[^a-z0-9]+",
        "-",
        original_name.lower()
    ).strip("-")

    return book_id

# Get all books from S3
def get_books():

    books = []

    paginator = s3.get_paginator("list_objects_v2")

    for page in paginator.paginate(
        Bucket=BUCKET_NAME,
        Prefix="books/"
    ):

        for obj in page.get("Contents", []):

            key = obj["Key"]

            if not key.lower().endswith(".pdf"):
                continue

            filename = key.split("/")[-1]

            book_id = generate_book_id(filename)

            title = filename.rsplit(".", 1)[0].replace("_", " ")

            cover_key = None

            # Find matching cover image
            for ext in [".jpg", ".jpeg", ".png"]:

                candidate = f"covers/{book_id}{ext}"

                try:
                    s3.head_object(
                        Bucket=BUCKET_NAME,
                        Key=candidate
                    )

                    cover_key = candidate
                    break

                except ClientError as error:

                    error_code = error.response.get(
                        "Error", {}
                    ).get("Code")

                    if error_code not in [
                        "404", "NoSuchKey", "NotFound"
                    ]:
                        raise

            # Generate temporary cover URL
            cover_url = None

            if cover_key:

                cover_url = s3.generate_presigned_url(
                    "get_object",
                    Params={
                        "Bucket": BUCKET_NAME,
                        "Key": cover_key
                    },
                    ExpiresIn=3600
                )

            books.append({
                "id": book_id,
                "title": title,
                "file_name": filename,
                "file_key": key,
                "cover_key": cover_key,
                "cover_url": cover_url
            })

    return books

# Main Lambda handler
def lambda_handler(event, context):

    try:

        # Read API Gateway request
        path = (
            event.get("rawPath")
            or event.get("path", "")
        )

        path = path.rstrip("/") or "/"

        method = (
            event.get("requestContext", {})
            .get("http", {})
            .get("method")
            or event.get("httpMethod", "GET")
        )

        params = event.get("queryStringParameters") or {}

        # Handle CORS preflight
        if method == "OPTIONS":

            return response(200, {
                "message": "CORS OK"
            })

        if method != "GET":

            return response(405, {
                "message": "Method not allowed"
            })

        # --------------------------------
        # API 1: LIST ALL BOOKS
        # GET /books
        # --------------------------------

        if path == "/books":

            books = get_books()

            return response(200, {
                "message": "Books retrieved successfully",
                "total_books": len(books),
                "books": books
            })

        # --------------------------------
        # API 2: SEARCH BOOKS
        # GET /search?keyword=python
        # --------------------------------

        elif path == "/search":

            keyword = params.get(
                "keyword", ""
            ).strip()

            if not keyword:

                return response(400, {
                    "message": "Please provide a search keyword"
                })

            books = get_books()

            results = [
                book for book in books
                if keyword.lower() in book["title"].lower()
                or keyword.lower() in book["file_name"].lower()
            ]

            return response(200, {
                "message": "Search completed successfully",
                "keyword": keyword,
                "total_results": len(results),
                "books": results
            })

        # --------------------------------
        # API 3: DOWNLOAD BOOK
        # GET /download?book_id=python-tutorial
        # --------------------------------

        elif path == "/download":

            book_id = params.get(
                "book_id", ""
            ).strip().lower()

            if not book_id:

                return response(400, {
                    "message": "Please provide book_id"
                })

            books = get_books()

            selected_book = next(
                (
                    book for book in books
                    if book["id"] == book_id
                ),
                None
            )

            if not selected_book:

                return response(404, {
                    "message": "Book not found"
                })

            file_key = selected_book["file_key"]

            # Generate temporary PDF download link
            download_url = s3.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": BUCKET_NAME,
                    "Key": file_key,
                    "ResponseContentDisposition":
                        f'attachment; filename="{selected_book["file_name"]}"'
                },
                ExpiresIn=300
            )

            return response(200, {
                "message": "Download link generated successfully",
                "book_id": book_id,
                "book_name": selected_book["title"],
                "download_url": download_url,
                "expires_in_seconds": 300
            })

        # --------------------------------
        # INVALID API PATH
        # --------------------------------

        else:

            return response(404, {
                "message": "API endpoint not found"
            })

    except Exception as error:

        print("ERROR:", str(error))

        return response(500, {
            "message": "Internal server error"
        })