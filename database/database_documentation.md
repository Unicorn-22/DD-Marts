Tables (app `shop`): user (includes profile and delivery address), category (product/restaurant/food), product,
restaurant, food, cartitem (per user), order, orderitem. Create them with `python manage.py migrate`.
MySQL: CREATE DATABASE ddmarts CHARACTER SET utf8mb4;
CREATE USER 'ddmarts'@'localhost' IDENTIFIED BY 'your-password';
GRANT ALL ON ddmarts.* TO 'ddmarts'@'localhost';
