import os
import tempfile

# The database location is read on import, so set it before importing the app.
os.environ["SHOW_MANAGER_DB_DIR"] = tempfile.mkdtemp()
