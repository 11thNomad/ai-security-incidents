# Invented example. This module is made up. It is read as text and is never run.
# Planted bad example for CK-48 (only-fetch-touches-network). It is a copy of tests/fixtures/good with one thing broken: this module is added. It is not the fetch command, and it imports a module that opens network connections.
import urllib.request
