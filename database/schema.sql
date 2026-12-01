CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS internships (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    department VARCHAR(100) NOT NULL,
    duration VARCHAR(50) NOT NULL,
    openings INT NOT NULL
);

CREATE TABLE IF NOT EXISTS internship_applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    applicant_id INT NOT NULL,
    internship_id INT NOT NULL,
    application_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL,
    FOREIGN KEY (applicant_id) REFERENCES users(id),
    FOREIGN KEY (internship_id) REFERENCES internships(id)
);

CREATE TABLE IF NOT EXISTS internship_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    applicant_id INT NOT NULL,
    internship_id INT NOT NULL,
    completion_date DATE,
    status VARCHAR(20) NOT NULL,
    FOREIGN KEY (applicant_id) REFERENCES users(id),
    FOREIGN KEY (internship_id) REFERENCES internships(id)
);

INSERT INTO users (name, email, password, role)
VALUES
    ('HR Manager', 'admin@example.com', 'admin123', 'HR Manager'),
    ('Applicant User', 'end_user@example.com', 'user123', 'Applicant')
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    password = VALUES(password),
    role = VALUES(role);

ALTER TABLE users ADD COLUMN qualification VARCHAR(100);
ALTER TABLE internships ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'Active';
ALTER TABLE internship_applications ADD COLUMN application_reason TEXT;
