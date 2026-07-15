-- Migration 002: Populate Engineering Courses
-- Comprehensive list of engineering courses offered in India

INSERT INTO courses (id, code, name, description, is_active) VALUES
('c1', 'CSE', 'Computer Science & Engineering', 'Focuses on computing, algorithms, software development, and data structures', TRUE),
('c2', 'IT', 'Information Technology', 'Specializes in IT infrastructure, networking, and database management', TRUE),
('c3', 'ECE', 'Electronics & Communication Engineering', 'Covers electronics, telecommunications, and signal processing', TRUE),
('c4', 'EE', 'Electrical Engineering', 'Focuses on electrical systems, power generation, and distribution', TRUE),
('c5', 'ME', 'Mechanical Engineering', 'Covers design, manufacturing, and mechanics of machines', TRUE),
('c6', 'CE', 'Civil Engineering', 'Focuses on construction, infrastructure, and structural design', TRUE),
('c7', 'CH', 'Chemical Engineering', 'Specializes in chemical processes and industrial chemistry', TRUE),
('c8', 'AE', 'Aerospace Engineering', 'Covers aircraft design, aerodynamics, and flight mechanics', TRUE),
('c9', 'PE', 'Production Engineering', 'Focuses on manufacturing processes and production management', TRUE),
('c10', 'BT', 'Biotechnology', 'Covers biological sciences and biotechnological processes', TRUE),
('c11', 'AG', 'Agricultural Engineering', 'Specializes in farm machinery and agricultural technology', TRUE),
('c12', 'AU', 'Automobile Engineering', 'Focuses on vehicle design and automotive systems', TRUE),
('c13', 'TE', 'Textile Engineering', 'Covers textile manufacturing and fiber technology', TRUE),
('c14', 'MA', 'Mining & Metallurgy', 'Specializes in mining processes and metal extraction', TRUE),
('c15', 'GE', 'Geological Engineering', 'Focuses on geological surveys and underground construction', TRUE),
('c16', 'EQ', 'Earthquake Engineering', 'Covers seismic analysis and earthquake-resistant design', TRUE),
('c17', 'EN', 'Environmental Engineering', 'Specializes in pollution control and waste management', TRUE),
('c18', 'WR', 'Water Resources Engineering', 'Focuses on water management and hydraulics', TRUE),
('c19', 'AI', 'Artificial Intelligence & Machine Learning', 'Covers AI, ML algorithms, and deep learning', TRUE),
('c20', 'IOT', 'Internet of Things', 'Specializes in IoT systems and embedded devices', TRUE);

-- Verify insertions
SELECT COUNT(*) as total_courses FROM courses;
