# Facebook Posts Automation

A Python-based desktop application for automating Facebook posts, group member scraping, and scheduled posting tasks. Built with PyQt5 for GUI, Selenium for browser automation, and SQLite3 for data storage.

![Screenshot](https://i.ibb.co/ysYqVdj/mainwindowfb.png)

## Features

- **User Management**: Create and manage multiple user accounts
- **Post Creation**: Create posts with text and/or media files
- **Target Management**: Add Facebook pages/groups as posting targets
- **Group Scraping**: Extract member lists from Facebook groups
- **Task Scheduling**: Schedule posts for specific dates and times
- **Batch Operations**: Post to multiple targets simultaneously
- **Data Import/Export**: Load posts and targets from JSON files

## Dependencies

- Python 3.6+
- selenium~=3.141.0
- pyqt5~=5.14.2
- pysqlite3
- keyring~=10.6.0
- cryptography>=3.2
- Mozilla GeckoDriver (for Firefox)

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install selenium pyqt5 pysqlite3 cryptography keyring
```

### 2. Install GeckoDriver

Download Mozilla GeckoDriver from: https://github.com/mozilla/geckodriver/releases

Place the geckodriver binary in:
- The project directory, OR
- Your system PATH, OR
- Specify the path in `Bot.py`

**Alternative Browser**: To use Chrome instead of Firefox, edit `Bot.py`:

```python
# Replace:
self.driver = webdriver.Firefox(options=self.options)

# With:
from selenium.webdriver.chrome.options import Options
self.driver = webdriver.Chrome(options=self.options)
```

## Usage

### Starting the Application

```bash
python main.py
```

### Step-by-Step Guide

#### 1. Create a User

1. Click the **"Add User"** button
2. Enter username and password
3. Click **OK**

![Add User](https://i.ibb.co/bd1L6dD/adduser.png)

#### 2. Login

1. Select your user from the dropdown
2. Optionally check **"Hide Browser"** for headless mode
3. Click **Login**

#### 3. Create a Post

1. Click **"Add Post"**
2. Enter post message (optional)
3. Browse and select media file (optional)
4. At least one field must be non-empty
5. Click **OK**

![Add Post](https://i.ibb.co/zVk5n97/addpost.png)

#### 4. Add Targets

1. Click **"Add Target"**
2. Enter Facebook URL (e.g., `https://www.facebook.com/groups/123456`)
3. Click **OK**

![Add Target](https://i.ibb.co/mFFSF8L/addtarget.png)

#### 5. Post to Targets

1. Select a post from the posts list
2. Select one or more targets (use Ctrl/Shift for multiple selection)
3. Click **Post**

#### 6. Scrape Group Members

1. Add a group target (e.g., `facebook.com/group/123456`)
2. Select the group target
3. Click **Scrape**
4. Member list will appear in the log

#### 7. Create Scheduled Tasks

1. Click **"Add Task"**
2. Enter task name
3. Select a post
4. Select one or more targets
5. Set date and time
6. Click **OK**

![Add Task](https://i.ibb.co/xF715Zs/addtask.png)

#### 8. Run Tasks

1. Select one or more tasks from the tasks list
2. Click **"Run Selected Tasks"**
3. Monitor progress in the task log

### Loading Data from JSON

You can bulk import posts and targets using a JSON file:

```json
{
    "posts":[
        {"msg":"sometext1", "media":""},
        {"msg":"sometext2", "media":"C:\\some_media_path"}
    ],
    "targets":[
        {"target": "https://www.facebook.com/groups/189076xxxx"},
        {"target": "https://www.facebook.com/groups/189076yyyy"}
    ]
}
```

Use the **"Load JSON File"** button to import.

## Project Structure

```
Facebook-Posts-Automation/
├── main.py              # GUI application entry point
├── Bot.py               # Facebook automation logic
├── requirements.txt     # Python dependencies
├── sample_data.json     # Example data file
├── README.md           # This file
└── facebook_bot.db     # SQLite database (created on first run)
```

## Database Schema

The application uses SQLite3 with the following tables:

- **users**: Stores user credentials
- **posts**: Stores post content and media paths
- **targets**: Stores Facebook URLs for posting
- **tasks**: Stores scheduled task information

## Important Notes

⚠️ **Facebook Terms of Service**: Be aware that automated posting and scraping may violate Facebook's Terms of Service. Use this tool responsibly and at your own risk.

⚠️ **Rate Limiting**: Avoid posting too frequently to prevent account restrictions.

⚠️ **Browser Compatibility**: The default browser is Firefox. Ensure you have the correct GeckoDriver version installed.

## Troubleshooting

### GeckoDriver Issues

If you encounter GeckoDriver errors:
1. Ensure GeckoDriver is in your PATH or project directory
2. Verify GeckoDriver version matches your Firefox version
3. Specify explicit path in `Bot.py`:
   ```python
   self.driver = webdriver.Firefox(executable_path="/path/to/geckodriver", options=self.options)
   ```

### Login Failures

Facebook may block automated logins:
1. Try using a dedicated test account
2. Ensure cookies/cache are cleared
3. Consider adding delays between actions

### GUI Not Responding

Long-running tasks execute in separate threads to keep the GUI responsive. If issues persist, check the logs for error messages.

## License

This project is provided as-is for educational purposes.

## Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

---

**Disclaimer**: This tool is for educational purposes only. The authors are not responsible for any misuse or violations of Facebook's Terms of Service.
