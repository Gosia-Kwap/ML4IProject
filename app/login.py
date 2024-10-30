import panel as pn
from widgets import username_input, password_input, login_button, username_input, password_input, retry_button
from admin_dashboard import admin_dashboard

  
def create_login_panel():
    login_panel = pn.Column(
        "# Login Panel",
        username_input,
        password_input,
        login_button,
        pn.pane.Markdown("## Enter your credentials")
    )

    return login_panel

# Check login credentials
def check_login(username, password):

    if username == "admin" and password == "admin":
        return "admin"
    else:
        return "invalid"
    
def show_login_panel(content_area):
    # Clear the current content area and display the login panel
    content_area.clear()
    content_area.append(create_login_panel())

# Show the appropriate dashboard
def show_dashboard(content_area):
    
    username = username_input.value
    password = password_input.value

    
    user_type = check_login(username, password)

    # Clear the content area and update based on user type
    content_area.clear()  # Clear the current content
    
    if user_type == "admin":
        content_area.append(admin_dashboard)  # Add the admin dashboard
    else:
        content_area.append(pn.pane.Markdown("Invalid login. Please try again. Given user: " + username + " and password: " + password))
        # Append the retry button to the content area
        content_area.append(retry_button)
    