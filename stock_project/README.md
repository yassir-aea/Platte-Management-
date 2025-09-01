# Pallet Stock Management System

This is a Django-based web application for managing a stock system based on pallets.

## Features

- **Product & Stock Management**: Manage products and view their stock levels.
- **Pallet System**: Track pallets with unique IDs, statuses, and contents.
- **Traceability**: Log and view the complete movement history of each pallet.
- **Inbound/Outbound Handling**: Register incoming and outgoing pallets.
- **Web Interface**: A user-friendly interface for all operations, including a dashboard, lists, and detail pages.
- **QR Code Generation**: Automatically generate and display QR codes for each pallet.

## Setup and Installation

1.  **Prerequisites**:
    *   Python 3.8+
    *   `pip` (Python package installer)

2.  **Clone the project or use the generated files.**

3.  **Navigate to the project directory**:
    ```bash
    cd stock_project
    ```

4.  **Create and activate a virtual environment (recommended)**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    # On Windows, use: venv\Scripts\activate
    ```

5.  **Install the dependencies**:
    ```bash
    pip install -r ../requirements.txt
    ```

6.  **Apply the database migrations**:
    ```bash
    python manage.py migrate
    ```

7.  **Create a superuser to access the admin panel**:
    ```bash
    python manage.py createsuperuser
    ```
    You will be prompted to enter a username, email, and password.

8.  **Run the development server**:
    ```bash
    python manage.py runserver
    ```

9.  **Access the application**:
    *   Web interface: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
    *   Admin panel: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

## Project Structure

-   `stock_project/`: The main Django project folder.
-   `stock/`: The core application for stock management.
    -   `models.py`: Defines the database schema.
    -   `views.py`: Contains the application logic (Class-Based Views).
    -   `forms.py`: Defines forms for data entry.
    -   `urls.py`: URL routing for the `stock` app.
    -   `admin.py`: Configuration for the Django admin interface.
-   `templates/`: HTML templates for the web interface.
-   `requirements.txt`: A list of Python package dependencies.
-   `manage.py`: Django's command-line utility. 