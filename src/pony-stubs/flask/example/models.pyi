from _typeshed import Incomplete
from flask_login import UserMixin

from pony.orm.core import Entity

db: Incomplete

class User(Entity, UserMixin):
    login: Incomplete
    password: Incomplete
    last_login: Incomplete
