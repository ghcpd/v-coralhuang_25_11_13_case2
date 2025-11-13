from flask_babel import Babel

b = Babel()
print([a for a in dir(b) if not a.startswith('_')])
