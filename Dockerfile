# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set the working directory inside the container
WORKDIR /code

# Copy the requirements.txt file into the container
COPY ./app/requirements_app.txt /code/requirements_app.txt

# Install any necessary dependencies
RUN pip install --no-cache-dir --upgrade -r /code/requirements_app.txt

# Set MPLCONFIGDIR to avoid permission issues for matplotlib
ENV MPLCONFIGDIR=/tmp/.matplotlib

# Set WebSocket origin for Bokeh to allow Hugging Face Spaces domain
ENV BOKEH_ALLOW_WS_ORIGIN=juliabelloni-weather-forecasting.hf.space
#ENV BOKEH_ALLOW_WS_ORIGIN=localhost:7860

# Copy the current directory contents into the container
COPY ./app .

# Command to run your Python application
CMD ["panel", "serve", "/code/app_visualize_data.py", "--address", "0.0.0.0", "--port", "7860", "--allow-websocket-origin", "weather-forecasting.hs.space"]