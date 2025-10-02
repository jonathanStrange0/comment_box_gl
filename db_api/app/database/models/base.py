from sqlalchemy import create_engine, inspect, Table, Column, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import logging
import os

Base = declarative_base()


class TableModel:
    """
    This class is used to dynamically create a model class based on a table name
    All you have to do is pass in the desired table name and you can use the class as a model for CRUD operations on that table

    We do assume that the table has an id column that is a string and is the primary key
    """

    def __init__(self, table_name):
        self.table_name = table_name
        self.engine = create_engine(os.environ.get("DATABASE_URL"))
        self.Session = sessionmaker(bind=self.engine)
        self.session = None
        self._create_model_class()

    def _create_model_class(self):
        insp = inspect(self.engine)
        columns = insp.get_columns(self.table_name)

        attrs = {'__tablename__': self.table_name,
                # this is needed to allow for multiple calls to the same function
                '__table_args__': {'extend_existing': True}
                }
        for column in columns:
            col_name = column['name']
            col_type = column['type']
            attrs[col_name] = Column(col_name, col_type)

        attrs['id'] = Column(String, primary_key=True, autoincrement=True)

        self.DynamicClass = type(self.table_name.title(), (Base,), attrs)

    def _get_session(self):
        if self.session is None:
            self.session = self.Session()
        return self.session

    def find(self, **kwargs):
        session = self._get_session()
        query = session.query(self.DynamicClass)
        for key, value in kwargs.items():
            if hasattr(self.DynamicClass, key):
                query = query.filter(getattr(self.DynamicClass, key) == value)
        results = query.all()
        session.close()
        return results

    def list_all(self, **kwargs):
        session = self._get_session()
        query = session.query(self.DynamicClass)
        # for key, value in kwargs.items():
        #     if hasattr(self.DynamicClass, key):
        #         query = query.filter(getattr(self.DynamicClass, key) == value)
        results = query.all()
        session.close()
        return results

    def update(self, obj):
        obj.updatedAt = datetime.utcnow()
        session = self._get_session()
        session.add(obj)
        session.commit()
        session.close()

    def add(self, obj):
        session = self._get_session()
        session.add(obj)
        session.commit()
        session.close()
    
    def add_bulk(self, obj_list: list):
        session = self._get_session()
        session.add_all(obj_list)
        session.commit()
        session.close()

    def delete(self, obj):
        session = self._get_session()
        session.delete(obj)
        session.commit()
        session.close()

