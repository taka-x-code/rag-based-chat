# Use a robust Python base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED 1

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose the port
EXPOSE 8000

# Command to run the application using uvicorn
# We use the entrypoint provided by docker-compose for complex setups,
# but define the standard run command here.
CMD ["uvicorn", "src.app:app", "--host", "0.0.0.0", "--port", "8000"]
