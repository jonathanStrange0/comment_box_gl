from app.database.models.base import TableModel
from sqlalchemy import join


class CommentModel(TableModel):
    def __init__(self):
        super().__init__("Comment")

    def find_all_comments(self, enterprise_id):
        session = self._get_session()
        query = (
            session.query(Comment, User)
            .filter(Comment.userId == User.id)
            .filter(User.enterpriseId == enterprise_id)
        )

        # for key, value in kwargs.items():
        #     if hasattr(self.DynamicClass, key):
        #         query = query.filter(getattr(self.DynamicClass, key) == value)
        results = query.all()
        session.close()
        return results





def CommentTable() -> TableModel:
    """_summary_
    returns an object that represents the Comment table

    Example:

    table_model = TableModel('orders')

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
    return TableModel("Comment")
