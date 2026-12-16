# Order Management Policy

## Order statuses

Completed:
The order has been successfully processed. Its item values can be included in completed sales revenue.

Pending:
The order has been created but is not yet completed. Do not count it as completed revenue.

Cancelled:
The order has been cancelled. Do not include it in completed sales revenue.

## Revenue calculation

Order item revenue is calculated as:

quantity multiplied by unit price.

Total completed revenue is the sum of order item revenue for orders whose status is completed.

## Customer spending

Customer spending is calculated by adding the value of all order items belonging to that customer's completed orders.
