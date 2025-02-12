FROM python:3.9-slim
# Install system dependencies needed to build psycopg2
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    python3-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory inside the container
WORKDIR /api

# Copy the dependencies file (requirements.txt)
COPY requirements.txt .

#help me get the right libpq please
RUN apt-get update && apt-get install -y libpq-dev

# Install the dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application files into the container
COPY . .

# Expose the port on which the API will run
EXPOSE 5000

# Command to run the Flask app
CMD ["python", "api.py"]

