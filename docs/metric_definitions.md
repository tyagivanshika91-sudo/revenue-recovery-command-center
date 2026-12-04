# Customer Lifecycle Metric Definitions

All lifecycle calculations use eligible paid orders and anchor recency to the latest eligible order date in the dataset.

## Eligible order

An order is included when it has a customer ID, a valid order timestamp, `amount_paid > 0`, and its status is not `Cancelled`, `RTO`, or `RTO (Returned to Origin)`.

## Churn proxy

A customer is included in the mature population only when their first eligible paid order occurred at least 90 days before the dataset end date. A mature customer is classified as churned when their last eligible paid order was 90 or more days before the dataset end date.

This is an inactivity proxy, not an observed churn label or causal model. Newly acquired customers without 90 days of observation are excluded from the churn-rate denominator.

## At-risk customer

A mature customer with 60–89 days since their last eligible paid order is classified as `At Risk`. Customers with fewer than 60 days since their last order are `Active`.

## 90-day retention

`100% - 90-day churn proxy rate` among mature customers. This is a snapshot of recent activity, not a forward-looking survival estimate.

## Revenue at Risk (12M)

The sum of eligible paid revenue recorded in the 365 days ending on the dataset end date for customers classified as churned by the 90-day inactivity proxy.

This is labelled historical revenue exposure. It is not a forecast, guaranteed loss, or confirmed recoverable revenue.

## Return rate

Returned item rows divided by fulfilled item rows (`item_status` is `Delivered` or `Returned`). Cancelled and RTO item rows are excluded from the denominator when item status is available.

## Retention cohort

A customer belongs to the calendar month of their first eligible paid order. Month 0 is the acquisition month. A customer is retained in a cohort-relative month if at least one eligible paid order is recorded in that month.

## Recovered revenue

Not calculated because the supplied dataset does not contain campaign, win-back contact, conversion, or recovered-payment outcome fields.

## Churn drivers

The dashboard compares observed churn-proxy rates across available customer attributes. These are descriptive associations and must not be interpreted as causal drivers.
