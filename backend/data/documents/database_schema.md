# Business Database Schema

The business database is SQLite and contains four tables.

## customers

Stores customer information.

Columns:
- customer_id: unique customer identifier
- name: customer name
- email: customer email address
- city: customer city
- country: customer country
- created_at: customer registration date

## products

Stores product catalogue information.

Columns:
- product_id: unique product identifier
- name: product name
- category: product category
- price: current product price
- stock_quantity: available stock

## orders

Stores customer orders.

Columns:
- order_id: unique order identifier
- customer_id: reference to customers.customer_id
- order_date: date of the order
- status: completed, pending or cancelled

## order_items

Stores products belonging to each order.

Columns:
- item_id: unique order item identifier
- order_id: reference to orders.order_id
- product_id: reference to products.product_id
- quantity: number of units purchased
- unit_price: price per unit at the time of purchase

## Relationships

customers.customer_id joins to orders.customer_id.

orders.order_id joins to order_items.order_id.

products.product_id joins to order_items.product_id.
