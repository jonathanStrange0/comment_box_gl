from app.database.models.base import TableModel

def UserTable() -> TableModel:
    """_summary_
    returns an objext that represents the User table

    Example:

    table_model = TableModel('orders', 'postgresql://user:password@localhost/dbname')

    # Find all orders with a total greater than 100
    orders = table_model.find(total=200)

    # Update an order
    order = orders[0]
    order.total = 250
    table_model.update(order)

    # Add a new order
    new_order = table_model.DynamicClass(total=150)
    table_model.add(new_order)

    # Delete an order
    table_model.delete(order)


    Returns:
        TableModel: a class representing the whole user table
    """
    return TableModel('User')