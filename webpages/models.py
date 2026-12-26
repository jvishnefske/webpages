from webpages import db


class FileInfo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    selected_file = db.Column(db.String(120), unique=False, nullable=True)

    def __repr__(self):
        return f"FileInfo('{self.selected_file}')"
