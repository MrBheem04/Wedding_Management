# Smart Wedding - Event Management System (Anti-Gravity Project)

A Full-Stack Web Application for Wedding and Event Management built using **Python Flask**, **React/HTML/CSS**, and **MySQL**, designed for the Anti-Gravity Project.

## Project Structure

```
Wedding_Management/
│
├── app.py                   # Main Flask Application (Routes, Models, Configs)
├── database_setup.sql       # SQL File for creating Database Schema locally
├── requirements.txt         # Project Dependencies
├── static/                  # Static assets (CSS, JS, Images, Uploads)
│   ├── css/                 
│   ├── js/
│   └── uploads/             # Directory for user and hall images
├── templates/               # HTML Templates
│   ├── admin/               # Admin dashboard and management pages
│   ├── auth/                # Login, Register, Forgot Password pages
│   ├── customer/            # Customer views (halls, booking, payments)
│   ├── owner/               # Hall owner dashboard and management pages
│   └── shared/              # Shared components (navbar, layout, notifications)
└── instance/                # Local SQLite fallbacks or dev DB instances
```

## Shared Database Connection Setup

To allow multiple developers to collaborate and connect to the **same centralized database** while working on the project, the database settings in `app.py` are mapped to the provided environment schema:

1. **Host a MySQL database**: Create a database instance on a cloud provider like **AWS RDS, PlanetScale, DigitalOcean, or Aiven**.
2. **Update `app.py` Configuration**: Have all developers adjust the following parameters inside the `app.py` file to point to your hosted database:
   ```python
   app.config['MYSQL_HOST'] = 'your-remote-db-hostname'
   app.config['MYSQL_USER'] = 'your-remote-db-username'
   app.config['MYSQL_PASSWORD'] = 'your-remote-db-password'
   app.config['MYSQL_DB'] = 'smartwedding'
   ```
   *Note: Never hardcode production credentials in the public GitHub repo. In a real environment, replace these with `os.environ.get()`.*

## Local Database Setup (For Offline Testing)

If you prefer to run the database locally during development:
1. Start your local MySQL Server (e.g., using XAMPP/WAMP or MySQL Workbench).
2. Execute the provided schema:
   ```bash
   mysql -u root -p < database_setup.sql
   ```
3. Update `app.py` to point to `localhost`.

## GitHub Collaboration Workflow

To ensure multiple team members can work efficiently:
1. **Clone the Repository**: 
   ```bash
   git clone <repository_url>
   cd Wedding_Management
   ```
2. **Create a Feature Branch**: Always create a branch before writing code.
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Commit and Push Changes**:
   ```bash
   git add .
   git commit -m "Added my feature"
   git push origin feature/your-feature-name
   ```
4. **Create a Pull Request (PR)**: Merging code should happen via GitHub PRs rather than directly pushing to the `main` branch.
