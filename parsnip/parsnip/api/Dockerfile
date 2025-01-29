FROM python:3.9-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the dependencies file (requirements.txt)
COPY requirements.txt .

# Install the dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application files into the container
COPY . .

# Expose the port on which the API will run
EXPOSE 5000

# Command to run the Flask app
CMD ["python", "app.py"]

