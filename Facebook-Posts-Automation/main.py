import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QComboBox, QCheckBox, QListWidget, QTextEdit, QFileDialog, QDialog, QLineEdit, QMessageBox, QTabWidget, QDateEdit, QTimeEdit
from PyQt5.QtCore import Qt, QThread, pyqtSignal
import sqlite3
import json
import os
from datetime import datetime

class AddUserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add User")
        layout = QVBoxLayout()
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        layout.addWidget(self.username_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)
        
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def get_credentials(self):
        return self.username_input.text(), self.password_input.text()


class AddPostDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Post")
        layout = QVBoxLayout()
        
        self.msg_input = QTextEdit()
        self.msg_input.setPlaceholderText("Post message (optional)")
        layout.addWidget(self.msg_input)
        
        media_layout = QHBoxLayout()
        self.media_input = QLineEdit()
        self.media_input.setPlaceholderText("Media file path (optional)")
        media_layout.addWidget(self.media_input)
        
        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.browse_media)
        media_layout.addWidget(browse_btn)
        layout.addLayout(media_layout)
        
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.validate_and_accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def browse_media(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Media File", "", "All Files (*)")
        if file_path:
            self.media_input.setText(file_path)
    
    def validate_and_accept(self):
        msg = self.msg_input.toPlainText().strip()
        media = self.media_input.text().strip()
        if not msg and not media:
            QMessageBox.warning(self, "Validation Error", "At least one field (message or media) must be non-empty.")
            return
        self.accept()
    
    def get_post_data(self):
        return self.msg_input.toPlainText(), self.media_input.text()


class AddTargetDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Target")
        layout = QVBoxLayout()
        
        self.target_input = QLineEdit()
        self.target_input.setPlaceholderText("Facebook URL (e.g., https://www.facebook.com/groups/123456)")
        layout.addWidget(self.target_input)
        
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.validate_and_accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def validate_and_accept(self):
        target = self.target_input.text().strip()
        if not target:
            QMessageBox.warning(self, "Validation Error", "Target URL cannot be empty.")
            return
        if not target.startswith("https://www.facebook.com/"):
            QMessageBox.warning(self, "Validation Error", "Please enter a valid Facebook URL.")
            return
        self.accept()
    
    def get_target(self):
        return self.target_input.text()


class AddTaskDialog(QDialog):
    def __init__(self, posts, targets, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Task")
        self.posts = posts
        self.targets = targets
        layout = QVBoxLayout()
        
        # Task name
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Task Name")
        layout.addWidget(QLabel("Task Name:"))
        layout.addWidget(self.name_input)
        
        # Select post
        layout.addWidget(QLabel("Select Post:"))
        self.post_combo = QComboBox()
        for post in posts:
            display_text = post[1][:50] + "..." if len(post[1]) > 50 else post[1]
            if post[2]:
                display_text += f" (media: {os.path.basename(post[2])})"
            self.post_combo.addItem(display_text, post[0])
        layout.addWidget(self.post_combo)
        
        # Select targets
        layout.addWidget(QLabel("Select Targets (Ctrl+Click for multiple):"))
        self.target_list = QListWidget()
        self.target_list.setSelectionMode(QListWidget.ExtendedSelection)
        for target in targets:
            self.target_list.addItem(target[1], target[0])
        layout.addWidget(self.target_list)
        
        # Date and time
        date_time_layout = QHBoxLayout()
        layout.addWidget(QLabel("Schedule Date:"))
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(datetime.now().date())
        date_time_layout.addWidget(self.date_edit)
        
        layout.addWidget(QLabel("Schedule Time:"))
        self.time_edit = QTimeEdit()
        self.time_edit.setTime(datetime.now().time())
        date_time_layout.addWidget(self.time_edit)
        layout.addLayout(date_time_layout)
        
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.validate_and_accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def validate_and_accept(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Validation Error", "Task name cannot be empty.")
            return
        if self.target_list.selectedItems():
            self.accept()
        else:
            QMessageBox.warning(self, "Validation Error", "Please select at least one target.")
    
    def get_task_data(self):
        selected_targets = [item.data(Qt.UserRole) for item in self.target_list.selectedItems()]
        return {
            'name': self.name_input.text(),
            'post_id': self.post_combo.currentData(),
            'target_ids': selected_targets,
            'date': self.date_edit.date().toString('yyyy-MM-dd'),
            'time': self.time_edit.time().toString('HH:mm')
        }


class TaskExecutor(QThread):
    log_signal = pyqtSignal(str)
    finished_signal = pyqtSignal()
    
    def __init__(self, tasks, user_id):
        super().__init__()
        self.tasks = tasks
        self.user_id = user_id
    
    def run(self):
        # Here you would integrate with Bot.py to execute the tasks
        self.log_signal.emit(f"Starting task execution for user {self.user_id}...")
        for task in self.tasks:
            self.log_signal.emit(f"Executing task: {task['name']}")
            # Simulate task execution
            import time
            time.sleep(1)
            self.log_signal.emit(f"Task {task['name']} completed.")
        self.log_signal.emit("All tasks completed.")
        self.finished_signal.emit()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Facebook Posts Automation")
        self.setGeometry(100, 100, 1000, 700)
        
        self.current_user = None
        self.init_db()
        self.init_ui()
    
    def init_db(self):
        self.conn = sqlite3.connect('facebook_bot.db')
        self.cursor = self.conn.cursor()
        
        # Create tables
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                message TEXT,
                media_path TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS targets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                url TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                post_id INTEGER NOT NULL,
                target_ids TEXT NOT NULL,
                scheduled_date TEXT NOT NULL,
                scheduled_time TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (post_id) REFERENCES posts(id)
            )
        ''')
        
        self.conn.commit()
    
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Tabs
        tabs = QTabWidget()
        main_layout.addWidget(tabs)
        
        # Login Tab
        login_tab = QWidget()
        login_layout = QVBoxLayout(login_tab)
        
        user_layout = QHBoxLayout()
        user_layout.addWidget(QLabel("Select User:"))
        self.user_combo = QComboBox()
        self.refresh_users()
        user_layout.addWidget(self.user_combo)
        add_user_btn = QPushButton("Add User")
        add_user_btn.clicked.connect(self.add_user)
        user_layout.addWidget(add_user_btn)
        login_layout.addLayout(user_layout)
        
        self.hide_browser_check = QCheckBox("Hide Browser (Headless)")
        login_layout.addWidget(self.hide_browser_check)
        
        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.login)
        login_layout.addWidget(login_btn)
        
        tabs.addTab(login_tab, "Login")
        
        # Post Tab
        post_tab = QWidget()
        post_layout = QVBoxLayout(post_tab)
        
        add_post_btn = QPushButton("Add Post")
        add_post_btn.clicked.connect(self.add_post)
        post_layout.addWidget(add_post_btn)
        
        self.posts_list = QListWidget()
        self.posts_list.itemSelectionChanged.connect(self.update_targets_for_post)
        post_layout.addWidget(self.posts_list)
        
        add_target_btn = QPushButton("Add Target")
        add_target_btn.clicked.connect(self.add_target)
        post_layout.addWidget(add_target_btn)
        
        self.targets_list = QListWidget()
        self.targets_list.setSelectionMode(QListWidget.ExtendedSelection)
        post_layout.addWidget(self.targets_list)
        
        post_btn = QPushButton("Post")
        post_btn.clicked.connect(self.create_post)
        post_layout.addWidget(post_btn)
        
        tabs.addTab(post_tab, "Post")
        
        # Scrape Tab
        scrape_tab = QWidget()
        scrape_layout = QVBoxLayout(scrape_tab)
        
        scrape_info = QLabel("Select a group target and click Scrape to extract members.")
        scrape_layout.addWidget(scrape_info)
        
        self.scrape_targets_list = QListWidget()
        self.scrape_targets_list.itemSelectionChanged.connect(self.update_scrape_targets)
        scrape_layout.addWidget(self.scrape_targets_list)
        
        scrape_btn = QPushButton("Scrape")
        scrape_btn.clicked.connect(self.scrape_group)
        scrape_layout.addWidget(scrape_btn)
        
        self.scrape_log = QTextEdit()
        self.scrape_log.setReadOnly(True)
        scrape_layout.addWidget(self.scrape_log)
        
        tabs.addTab(scrape_tab, "Scrape")
        
        # Tasks Tab
        tasks_tab = QWidget()
        tasks_layout = QVBoxLayout(tasks_tab)
        
        add_task_btn = QPushButton("Add Task")
        add_task_btn.clicked.connect(self.add_task)
        tasks_layout.addWidget(add_task_btn)
        
        self.tasks_list = QListWidget()
        self.tasks_list.setSelectionMode(QListWidget.ExtendedSelection)
        tasks_layout.addWidget(self.tasks_list)
        
        run_task_btn = QPushButton("Run Selected Tasks")
        run_task_btn.clicked.connect(self.run_tasks)
        tasks_layout.addWidget(run_task_btn)
        
        self.task_log = QTextEdit()
        self.task_log.setReadOnly(True)
        tasks_layout.addWidget(self.task_log)
        
        tabs.addTab(tasks_tab, "Tasks")
        
        # Load File Tab
        load_tab = QWidget()
        load_layout = QVBoxLayout(load_tab)
        
        load_info = QLabel("Load posts and targets from a JSON file.")
        load_layout.addWidget(load_info)
        
        load_file_btn = QPushButton("Load JSON File")
        load_file_btn.clicked.connect(self.load_file)
        load_layout.addWidget(load_file_btn)
        
        self.load_log = QTextEdit()
        self.load_log.setReadOnly(True)
        load_layout.addWidget(self.load_log)
        
        tabs.addTab(load_tab, "Load File")
    
    def refresh_users(self):
        self.user_combo.clear()
        self.cursor.execute("SELECT id, username FROM users")
        users = self.cursor.fetchall()
        for user in users:
            self.user_combo.addItem(user[1], user[0])
    
    def add_user(self):
        dialog = AddUserDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            username, password = dialog.get_credentials()
            try:
                self.cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
                self.conn.commit()
                self.refresh_users()
                QMessageBox.information(self, "Success", "User added successfully!")
            except sqlite3.IntegrityError:
                QMessageBox.warning(self, "Error", "Username already exists.")
    
    def login(self):
        if self.user_combo.count() == 0:
            QMessageBox.warning(self, "Error", "No users found. Please add a user first.")
            return
        
        user_id = self.user_combo.currentData()
        username = self.user_combo.currentText()
        self.current_user = user_id
        QMessageBox.information(self, "Success", f"Logged in as {username}")
        self.load_user_data()
    
    def load_user_data(self):
        if not self.current_user:
            return
        
        # Load posts
        self.posts_list.clear()
        self.cursor.execute("SELECT id, message, media_path FROM posts WHERE user_id = ?", (self.current_user,))
        posts = self.cursor.fetchall()
        for post in posts:
            display_text = post[1][:50] + "..." if post[1] and len(post[1]) > 50 else (post[1] or "")
            if post[2]:
                display_text += f" (media: {os.path.basename(post[2])})"
            self.posts_list.addItem(display_text, post[0])
        
        # Load targets
        self.targets_list.clear()
        self.scrape_targets_list.clear()
        self.cursor.execute("SELECT id, url FROM targets WHERE user_id = ?", (self.current_user,))
        targets = self.cursor.fetchall()
        for target in targets:
            self.targets_list.addItem(target[1], target[0])
            self.scrape_targets_list.addItem(target[1], target[0])
        
        # Load tasks
        self.tasks_list.clear()
        self.cursor.execute("SELECT id, name, scheduled_date, scheduled_time FROM tasks WHERE user_id = ?", (self.current_user,))
        tasks = self.cursor.fetchall()
        for task in tasks:
            self.tasks_list.addItem(f"{task[1]} ({task[2]} {task[3]})", task[0])
    
    def add_post(self):
        if not self.current_user:
            QMessageBox.warning(self, "Error", "Please login first.")
            return
        
        dialog = AddPostDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            message, media_path = dialog.get_post_data()
            self.cursor.execute("INSERT INTO posts (user_id, message, media_path) VALUES (?, ?, ?)", 
                              (self.current_user, message, media_path))
            self.conn.commit()
            self.load_user_data()
            QMessageBox.information(self, "Success", "Post added successfully!")
    
    def add_target(self):
        if not self.current_user:
            QMessageBox.warning(self, "Error", "Please login first.")
            return
        
        dialog = AddTargetDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            target_url = dialog.get_target()
            self.cursor.execute("INSERT INTO targets (user_id, url) VALUES (?, ?)", 
                              (self.current_user, target_url))
            self.conn.commit()
            self.load_user_data()
            QMessageBox.information(self, "Success", "Target added successfully!")
    
    def create_post(self):
        if not self.current_user:
            QMessageBox.warning(self, "Error", "Please login first.")
            return
        
        selected_posts = self.posts_list.selectedItems()
        selected_targets = self.targets_list.selectedItems()
        
        if not selected_posts:
            QMessageBox.warning(self, "Error", "Please select a post.")
            return
        
        if not selected_targets:
            QMessageBox.warning(self, "Error", "Please select at least one target.")
            return
        
        # Here you would integrate with Bot.py to actually post
        QMessageBox.information(self, "Info", f"Would post to {len(selected_targets)} targets. Integration with Bot.py required.")
    
    def scrape_group(self):
        if not self.current_user:
            QMessageBox.warning(self, "Error", "Please login first.")
            return
        
        selected_items = self.scrape_targets_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select a group target to scrape.")
            return
        
        target_url = selected_items[0].text()
        self.scrape_log.append(f"Scraping members from: {target_url}")
        self.scrape_log.append("Integration with Bot.py required for actual scraping.")
        # Here you would integrate with Bot.py to scrape group members
    
    def add_task(self):
        if not self.current_user:
            QMessageBox.warning(self, "Error", "Please login first.")
            return
        
        # Get posts and targets for this user
        self.cursor.execute("SELECT id, message, media_path FROM posts WHERE user_id = ?", (self.current_user,))
        posts = self.cursor.fetchall()
        
        self.cursor.execute("SELECT id, url FROM targets WHERE user_id = ?", (self.current_user,))
        targets = self.cursor.fetchall()
        
        if not posts:
            QMessageBox.warning(self, "Error", "Please create at least one post first.")
            return
        
        if not targets:
            QMessageBox.warning(self, "Error", "Please create at least one target first.")
            return
        
        dialog = AddTaskDialog(posts, targets, self)
        if dialog.exec_() == QDialog.Accepted:
            task_data = dialog.get_task_data()
            target_ids_str = json.dumps(task_data['target_ids'])
            self.cursor.execute("""
                INSERT INTO tasks (user_id, name, post_id, target_ids, scheduled_date, scheduled_time) 
                VALUES (?, ?, ?, ?, ?, ?)
            """, (self.current_user, task_data['name'], task_data['post_id'], 
                  target_ids_str, task_data['date'], task_data['time']))
            self.conn.commit()
            self.load_user_data()
            QMessageBox.information(self, "Success", "Task added successfully!")
    
    def run_tasks(self):
        if not self.current_user:
            QMessageBox.warning(self, "Error", "Please login first.")
            return
        
        selected_items = self.tasks_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select at least one task to run.")
            return
        
        task_ids = [item.data(Qt.UserRole) for item in selected_items]
        
        # Get task details
        tasks = []
        for task_id in task_ids:
            self.cursor.execute("SELECT name, post_id, target_ids, scheduled_date, scheduled_time FROM tasks WHERE id = ?", (task_id,))
            task = self.cursor.fetchone()
            tasks.append({
                'id': task_id,
                'name': task[0],
                'post_id': task[1],
                'target_ids': json.loads(task[2]),
                'scheduled_date': task[3],
                'scheduled_time': task[4]
            })
        
        # Start task executor thread
        self.task_executor = TaskExecutor(tasks, self.current_user)
        self.task_executor.log_signal.connect(lambda msg: self.task_log.append(msg))
        self.task_executor.finished_signal.connect(lambda: QMessageBox.information(self, "Done", "All tasks completed."))
        self.task_executor.start()
    
    def load_file(self):
        if not self.current_user:
            QMessageBox.warning(self, "Error", "Please login first.")
            return
        
        file_path, _ = QFileDialog.getOpenFileName(self, "Load JSON File", "", "JSON Files (*.json)")
        if not file_path:
            return
        
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            posts_count = 0
            targets_count = 0
            
            # Load posts
            if 'posts' in data:
                for post in data['posts']:
                    msg = post.get('msg', '')
                    media = post.get('media', '')
                    self.cursor.execute("INSERT INTO posts (user_id, message, media_path) VALUES (?, ?, ?)",
                                      (self.current_user, msg, media))
                    posts_count += 1
            
            # Load targets
            if 'targets' in data:
                for target in data['targets']:
                    url = target.get('target', '')
                    self.cursor.execute("INSERT INTO targets (user_id, url) VALUES (?, ?)",
                                      (self.current_user, url))
                    targets_count += 1
            
            self.conn.commit()
            self.load_user_data()
            
            self.load_log.append(f"Successfully loaded {posts_count} posts and {targets_count} targets.")
            QMessageBox.information(self, "Success", f"Loaded {posts_count} posts and {targets_count} targets.")
        
        except json.JSONDecodeError:
            QMessageBox.warning(self, "Error", "Invalid JSON file format.")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Error loading file: {str(e)}")
    
    def closeEvent(self, event):
        self.conn.close()
        event.accept()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
