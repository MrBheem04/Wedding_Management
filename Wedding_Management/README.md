# Wedding & Event Management System

A Full-Stack Wedding and Event Management System built with Flask, SQLAlchemy, SQLite, HTML5, CSS3, and Bootstrap.

## Features
- **3 User Roles**: Admin, Hall Owner, Customer
- **Authentication**: Role-based access control with Flask-Login
- **Admin**: Approve/Reject Halls, View Users/Owners, See Statistics
- **Hall Owner**: Add new Halls with details & images, View their own halls.
- **Customer**: Browse approved halls, book a hall, select catering and decorations, view booking history, edit profile.
- **Dynamic Database**: SQLite with SQLAlchemy ORM.

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**
   ```bash
   python app.py
   ```
   The database tables and initial Dummy Admin user/catering/decoration will be automatically seeded on the first run.

3. **Login Details (Seed)**
   - **Admin Email**: admin@example.com
   - **Admin Password**: admin

## Project Structure
Standard Flask Monolith Structure using Templates, Static files (CSS/JS) and SQLite File.
