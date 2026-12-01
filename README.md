# Internship Application Management System

A web-based Internship Application Management System developed using **Python Flask and MySQL** to simplify and manage the complete internship application process.

The system provides separate interfaces for HR Managers and Applicants, allowing organizations to publish internship opportunities, receive applications, manage applicant selection workflows, and maintain application history through a centralized platform.

**Project Status:** Completed – All 14 Tasks Implemented

---

## Overview

Managing internship applications manually can be time-consuming and difficult to track. This project provides a centralized platform where applicants can explore internship opportunities and submit applications, while HR Managers can manage internships, review applications, and update application statuses.

The application uses role-based access control to provide different functionalities to HR Managers and Applicants.

## Features

### Applicant Module
- Applicant registration and login.
- Secure session-based authentication.
- Applicant dashboard.
- Browse available internship opportunities.
- View internship details.
- Submit internship applications.
- Track application status.
- View application history.

### HR Manager Module
- HR Manager authentication.
- Dedicated HR dashboard.
- Add new internship opportunities.
- View all internship records.
- Edit existing internship details.
- Delete internship opportunities.
- View submitted applicant applications.
- Approve or reject applications.
- Manage application processing workflows.
- Track HR activity and application history.

### Security and Access Control
- Role-based access control (RBAC).
- Separate HR Manager and Applicant dashboards.
- Protected routes and session management.
- Password hashing.
- Environment-based configuration using `.env`.
- Sensitive configuration files excluded from GitHub.

---

## Project Completion – All 14 Tasks

All 14 tasks specified in the project requirements have been implemented.

| Task | Description | Status |
|---|---|---|
| 01 | Project Setup & Database Design | Completed |
| 02 | Database Connectivity | Completed |
| 03 | Applicant Registration | Completed |
| 04 | Login & Session Management | Completed |
| 05 | Navigation & Role Protection | Completed |
| 06 | HR Manager Dashboard | Completed |
| 07 | Add Internship | Completed |
| 08 | HR View Records | Completed |
| 09 | Edit & Delete Internships | Completed |
| 10 | Applicant Internship Browsing | Completed |
| 11 | Internship Applications | Completed |
| 12 | HR Workflow Management | Completed |
| 13 | Application Completion Management | Completed |
| 14 | HR & Applicant History Tracking | Completed |

**Overall Progress: 14/14 Tasks Completed (100%)**

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| MySQL | Relational database |
| HTML5 | Page structure |
| CSS3 | Styling and responsive layouts |
| JavaScript | Client-side interactions |
| PyMySQL | MySQL database connectivity |
| python-dotenv | Environment variable management |
| Git & GitHub | Version control and source code management |

---

## Project Structure

```text
intern/
│
├── app.py
│
├── .env.example
├── .gitignore
│
├── controllers/
│   ├── __init__.py
│   ├── applicant_controller.py
│   ├── auth_controller.py
│   ├── auth_helpers.py
│   ├── dashboard_controller.py
│   ├── db_controller.py
│   ├── hr_controller.py
│   └── main_controller.py
│
├── database/
│   └── schema.sql
│
├── models/
│   ├── __init__.py
│   ├── applicant_model.py
│   ├── db_helpers.py
│   ├── history_model.py
│   ├── hr_model.py
│   ├── internship_model.py
│   └── user_model.py
│
├── static/
│   └── css/
│       ├── applicant_application.css
│       ├── applicant_dashboard.css
│       ├── applicant_internships.css
│       ├── dashboard.css
│       ├── history.css
│       ├── hr_add_internship.css
│       ├── hr_dashboard.css
│       ├── hr_internships.css
│       ├── hr_workflow.css
│       ├── login.css
│       └── register.css
│
└── templates/
    ├── applicant_application_form.html
    ├── applicant_applications.html
    ├── applicant_base.html
    ├── applicant_dashboard.html
    ├── applicant_history.html
    ├── applicant_internships.html
    ├── hr_add_internship.html
    ├── hr_application_requests.html
    ├── hr_base.html
    ├── hr_dashboard.html
    ├── hr_edit_internship.html
    ├── hr_history.html
    ├── hr_internship_processing.html
    ├── hr_internships.html
    ├── login.html
    └── register.html
```

---

## Database Design

The application uses MySQL as its primary database.

The database manages information related to:

- User accounts and authentication.
- Internship opportunities.
- Applicant information and applications.
- Application status and processing history.

The database schema is available in:

```text
database/schema.sql
```

---

## Installation and Setup

Follow these steps to run the project locally.

### 1. Clone the repository

```bash
git clone https://github.com/ShreyasSwasti/intern.git
```

### 2. Navigate to the project directory

```bash
cd intern
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

Install the packages required by the application:

```bash
pip install Flask PyMySQL python-dotenv
```

If a `requirements.txt` file is provided, you can instead install dependencies using:

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your own database credentials and application secret key using the variable names expected by the application.

**Important:** Never upload your actual `.env` file or database passwords to GitHub.

### 6. Configure the MySQL database

- Start your MySQL server.
- Create the database required by the application.
- Execute the SQL commands from `database/schema.sql`.
- Configure your database connection details in `.env`.

### 7. Run the application

```bash
python app.py
```

Open your browser and visit the local URL displayed in the terminal.

---

## Application Workflow

### Applicant Workflow

1. Register a new account.
2. Log in to the application.
3. Explore available internships.
4. Select an internship opportunity.
5. Submit an application.
6. Track application progress.
7. View application history.

### HR Manager Workflow

1. Log in using an HR Manager account.
2. Access the HR dashboard.
3. Create and manage internship opportunities.
4. View submitted applications.
5. Review applicant information.
6. Approve or reject applications.
7. Manage application processing and history.

---

## Future Enhancements

Although all 14 required project tasks have been completed, the system can be extended with additional features such as:

- Email notifications for application updates.
- Resume upload and document management.
- Advanced applicant filtering and search.
- Internship analytics and reporting.
- Export application records to PDF or Excel.
- Cloud deployment and online hosting.

---

## Project Information

**Project Name:** Internship Application Management System

**Project Type:** Web-Based Application

**Backend:** Python Flask

**Database:** MySQL

**Project Status:** Completed

**Requirement Completion:** 14/14 Tasks

---

## Author

**Shreyas Swasti**

GitHub: [@ShreyasSwasti](https://github.com/ShreyasSwasti)

---

## Acknowledgement

This project was developed as part of an academic software development assignment to gain practical experience in Python web development, database management, authentication, role-based access control, and full-stack application development.

Thanks to everyone who supported the development and completion of this project.

---

**If you find this project useful, feel free to explore the repository!**
