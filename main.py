from shopify_functions import graphql
from main_functions import write_to_googlesheets
from datetime import datetime
import pytz

def main():
    # set timezone to New Zealand
    nz = pytz.timezone("Pacific/Auckland")

    flatten_products = []
    products_query = """query {
                        shop {
                            id
                            name
                            email
                        }
                        products(first:250) {
                            nodes {
                            id
                            title
                            description
                            vendor
                            productType
                            status
                            variants(first:10) {
                                nodes {
                                    id
                                    title
                                    price
                                    inventoryQuantity
                                }
                            }
                        }}
                        orders(first: 250) {
                            nodes {
                            id
                            name
                            createdAt
                            displayFinancialStatus
                            displayFulfillmentStatus
                            totalPriceSet {
                                shopMoney {
                                amount
                                }
                            }
                            customer {
                                firstName
                                lastName
                                email
                            }
                            lineItems(first: 10) {
                                nodes {
                                title
                                quantity
                                originalTotalSet {
                                    shopMoney {
                                    amount
                                    }
                                }
                                }
                            }
                            }
                        }
                        customers(first: 50) {
                            nodes {
                            id
                            firstName
                            lastName
                            email
                            createdAt
                            numberOfOrders
                            amountSpent {
                                amount
                            }
                            }
                        }
                    }"""
    data = graphql(products_query)

    products = data['products']['nodes']
    for product in products:
        for variant in product['variants']['nodes']:
            flatten_products.append({
                'product_name': product['title'],
                'variant_name': variant['title'],
                'variant_price': float(variant['price']),
                'vendor': product['vendor'],
                'variant_inventoryQuantity': int(variant['inventoryQuantity']),
                'description': product['description'],
                'vendor': product['vendor'],
                'productType': product['productType'],
                'status': product['status'],
            }) 
    write_to_googlesheets(flatten_products, "shopify_data", 0, "Products")

    orders = data['orders']['nodes']
    flatten_orders = []
    for order in orders:
        for item in order["lineItems"]["nodes"]:
            utc_time = datetime.fromisoformat(order['createdAt'].replace("Z", "+00:00"))
            local_time = utc_time.astimezone(nz)

            flatten_orders.append({
                'order_id': order['name'],
                'order_createdAt': local_time.strftime("%Y-%m-%d %H:%M:%S"),
                'order_date': local_time.strftime("%Y-%m-%d"),
                'order_totalPrice': float(order['totalPriceSet']['shopMoney']['amount']),
                'order_financial_status': order['displayFinancialStatus'],
                'order_fulfillment_status': order['displayFulfillmentStatus'],
                'customer_firstName': order['customer']['firstName'],
                'customer_lastName': order['customer']['lastName'],
                'customer_email': order['customer']['email'],
                'item_name': item['title'],
                'item_quantity': int(item['quantity']),
                'item_totalPrice': float(item['originalTotalSet']['shopMoney']['amount'])
            })
    write_to_googlesheets(flatten_orders, "shopify_data", 1, "Orders")

    customers = data['customers']['nodes']
    flatten_customers = []
    for customer in customers:
        utc_time = datetime.fromisoformat(customer['createdAt'].replace("Z", "+00:00"))
        local_time = utc_time.astimezone(nz)

        flatten_customers.append({
            'customer_firstName': customer['firstName'],
            'customer_lastName': customer['lastName'],
            'customer_email': customer['email'],
            'customer_createdAt': local_time.strftime("%Y-%m-%d %H:%M:%S"),
            'customer_date': local_time.strftime("%Y-%m-%d"),
            'customer_numberOfOrders': int(customer['numberOfOrders']),
            'customer_amountSpent': float(customer['amountSpent']['amount'])
        })
    write_to_googlesheets(flatten_customers, "shopify_data", 2, "Customers")
    


if __name__ == "__main__":
    main()