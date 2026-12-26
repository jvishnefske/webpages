#!/usr/bin/python3
"""Recreate the database tables (drops any existing data)."""

from webpages import app, db

with app.app_context():
    db.drop_all()
    db.create_all()
