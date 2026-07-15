-- Migration 003: Populate Indian States
-- Complete list of Indian states and union territories

INSERT INTO states (id, name, state_code, region, is_active) VALUES
-- Northern States
('s1', 'Jammu & Kashmir', 'JK', 'North', TRUE),
('s2', 'Himachal Pradesh', 'HP', 'North', TRUE),
('s3', 'Punjab', 'PB', 'North', TRUE),
('s4', 'Haryana', 'HR', 'North', TRUE),
('s5', 'Delhi', 'DL', 'North', TRUE),
('s6', 'Uttar Pradesh', 'UP', 'North', TRUE),
('s7', 'Uttarakhand', 'UT', 'North', TRUE),

-- Eastern States
('s8', 'Bihar', 'BR', 'East', TRUE),
('s9', 'Jharkhand', 'JH', 'East', TRUE),
('s10', 'Odisha', 'OD', 'East', TRUE),
('s11', 'West Bengal', 'WB', 'East', TRUE),

-- North-Eastern States
('s12', 'Assam', 'AS', 'Northeast', TRUE),
('s13', 'Meghalaya', 'ML', 'Northeast', TRUE),
('s14', 'Manipur', 'MN', 'Northeast', TRUE),
('s15', 'Mizoram', 'MZ', 'Northeast', TRUE),
('s16', 'Nagaland', 'NL', 'Northeast', TRUE),
('s17', 'Sikkim', 'SK', 'Northeast', TRUE),
('s18', 'Tripura', 'TR', 'Northeast', TRUE),
('s19', 'Arunachal Pradesh', 'AR', 'Northeast', TRUE),

-- Central States
('s20', 'Madhya Pradesh', 'MP', 'Central', TRUE),
('s21', 'Chhattisgarh', 'CT', 'Central', TRUE),

-- Western States
('s22', 'Rajasthan', 'RJ', 'West', TRUE),
('s23', 'Gujarat', 'GJ', 'West', TRUE),
('s24', 'Maharashtra', 'MH', 'West', TRUE),
('s25', 'Goa', 'GA', 'West', TRUE),

-- Southern States
('s26', 'Karnataka', 'KA', 'South', TRUE),
('s27', 'Telangana', 'TG', 'South', TRUE),
('s28', 'Andhra Pradesh', 'AP', 'South', TRUE),
('s29', 'Tamil Nadu', 'TN', 'South', TRUE),
('s30', 'Kerala', 'KL', 'South', TRUE),

-- Union Territories
('s31', 'Ladakh', 'LD', 'North', TRUE),
('s32', 'Puducherry', 'PY', 'South', TRUE),
('s33', 'Andaman & Nicobar', 'AN', 'South', TRUE),
('s34', 'Lakshadweep', 'LS', 'South', TRUE),
('s35', 'Chandigarh', 'CH', 'North', TRUE),
('s36', 'Dadar & Nagar Haveli', 'DD', 'West', TRUE);

-- Verify insertions
SELECT COUNT(*) as total_states FROM states;
SELECT DISTINCT region, COUNT(*) as count FROM states GROUP BY region;
