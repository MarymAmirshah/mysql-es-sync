USE myapp_db;

CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

INSERT INTO products (name, description, price) VALUES
('Laptop Pro', 'High-performance laptop with 16GB RAM and 512GB SSD.', 1200.00),
('Wireless Mouse', 'Ergonomic design, 1000 DPI sensor.', 25.99),
('Mechanical Keyboard', 'RGB backlit, clicky switches.', 89.50),
('USB-C Hub', '7-in-1 adapter with HDMI, USB 3.0, and Power Delivery.', 49.99),
('Gaming Headset', 'Surround sound, noise-cancelling microphone.', 75.00);