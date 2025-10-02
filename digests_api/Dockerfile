# Dockerfile

# Use the official Python base image
FROM python:3.9-slim

# Set the working directory
WORKDIR /app

# Copy the requirements file
COPY requirements.txt .

# Install the dependencies
RUN pip install --no-cache-dir -r requirements.txt

RUN pip install  --verbose --no-cache-dir -i http://root:espresso113@192.168.68.125:8080/simple --trusted-host 192.168.68.125 comment_box_util

# Copy the application files
COPY . .

# Expose the FastAPI port
EXPOSE 80

# Start the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"]
