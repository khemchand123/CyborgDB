FROM python:3.10

# Set the working directory
WORKDIR /usr/src/app

# Copy requirements.txt
COPY requirements.txt ./

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Expose the port the app runs on
EXPOSE 15001

# Set environment variable for port
ENV PORT=15001

# Command to run the application
CMD ["python", "app.py"]