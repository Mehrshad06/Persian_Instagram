import time
import sys
import json
from rich.console import Console
from rich.text import Text
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

console = Console()
DB_FILE = "database.json"

def load_data():
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"users": {}, "posts": [], "stories": []}

def save_data(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

def migrate_data():
    data = load_data()
    for post in data["posts"]:
        for comment in post["comments"]:
            if "likes" not in comment:
                comment["likes"] = 0
    for story in data["stories"]:
        if "views" not in story:
            story["views"] = 0
        if "likes" not in story:
            story["likes"] = 0

    save_data(data)

def animated_text(text, delay=0.05):
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def welcome_animation():
    console.clear()
    text = "\n\n welcome to Persion_instagram (〃￣︶￣)人(￣︶￣〃)"
    animated_text(text, 0.05)
    time.sleep(1)
    console.clear()

def register():
    console.print("[bold cyan]Sign Up[/bold cyan]")
    email = Prompt.ask("📧 Enter Email")
    if "@" in email:
        left , right = email.split('@')
        if len(left) == 0 or len(right) == 0 :
             console.print("[red]Invalid Email![/red]")
             return
    if "." in email:
        left , right = email.split('.')
        if len(left) == 0 or len(right) == 0: 
            console.print("[red]Invalid Email![/red]")
            return
    else:
        console.print("[red]Invalid Email![/red]")
        return
    username = Prompt.ask("👤 Enter username")
    password = Prompt.ask("🔒 Enter password", password=True)
    data = load_data()
    if username in data["users"]:
        console.print("[red]Username already exists![/red]")
        return
    data["users"][username] = {"password": password, "email": email, "posts": [], "messages": {}}
    save_data(data)
    console.print("[green]Registration successful![/green]")

def login():
    console.print("[bold cyan]Log In[/bold cyan]")
    username = Prompt.ask("👤 Username")
    password = Prompt.ask("🔒 Password", password=True)
    data = load_data()
    if username not in data["users"] or data["users"][username]["password"] != password:
        console.print("[red]Invalid Username or Password![/red]")
        return None
    console.print(f"✔ Welcome back, [bold cyan]{username}[/bold cyan]!", style="bold green")
    return username

def create_post(username):
    console.print("[bold cyan]Create a Post[/bold cyan]")
    caption = Prompt.ask("✍ Enter caption")
    data = load_data()
    post = {"user": username, "caption": caption, "likes": 0, "comments": []}
    data["posts"].append(post)
    save_data(data)
    console.print("[green]Post created successfully![/green]")
    return

def view_posts(username):
    console.print("[bold cyan]Home - Posts[/bold cyan]")
    data = load_data()
    if not data["posts"]:
        console.print("[yellow]No posts available![/yellow]")
        return 
    
    
    table = Table(title="Posts")
    table.add_column("Index", justify="center")
    table.add_column("User", style="cyan")
    table.add_column("Caption", style="magenta")
    table.add_column("Likes", justify="center")
    table.add_column("Comments", justify="center")
    
    for idx, post in enumerate(data["posts"]):
        table.add_row(str(idx), post["user"], post["caption"], str(post["likes"]), str(len(post["comments"])))
    
    console.print(table)
    
    while True:
        action = Prompt.ask("[bold yellow]Choose an action: (L)ike, (C)omment, (V)iew Comments, (B)ack[/bold yellow]", choices=["L", "C", "V", "B"])
        if action == "B":
            break
        elif action in ["L", "C", "V"]:
            post_index = Prompt.ask("Enter post index", default="0")
            if not post_index.isdigit() or int(post_index) >= len(data["posts"]):
                console.print("[red]Invalid index![/red]")
                continue
            post_index = int(post_index)
            if action == "L":
                like_post(post_index)
            elif action == "C":
                comment_post(post_index, username)
            elif action == "V":
                view_comments(post_index)

def like_post(post_index):
    data = load_data()
    data["posts"][post_index]["likes"] += 1
    save_data(data)
    console.print("❤️ Post liked!")

def comment_post(post_index, username):
    comment = Prompt.ask("💬 Enter your comment")
    data = load_data()
    data["posts"][post_index]["comments"].append({"user": username, "text": comment, "likes": 0})
    save_data(data)
    console.print("💬 Comment added!")

def view_comments(post_index):
    data = load_data()
    comments = data["posts"][post_index]["comments"]
    if not comments:
        console.print("[yellow]No comments yet![/yellow]")
        return
    
    table = Table(title="Comments")
    table.add_column("Index", justify="center")
    table.add_column("User", style="cyan")
    table.add_column("Comment", style="magenta")
    table.add_column("Likes", justify="center")
    
    for idx, comment in enumerate(comments):
        likes = comment.get("likes", 0)
        table.add_row(str(idx), comment["user"], comment["text"], str(likes))
    
    console.print(table)
    
    while True:
        action = Prompt.ask("[bold yellow]Choose an action: (L)ike Comment, (B)ack[/bold yellow]", choices=["L", "B"])
        if action == "B":
            break
        elif action == "L":
            comment_index = Prompt.ask("Enter comment index", default="0")
            if not comment_index.isdigit() or int(comment_index) >= len(comments):
                console.print("[red]Invalid index![/red]")
                continue
            like_comment(post_index, int(comment_index))

def like_comment(post_index, comment_index):
    data = load_data()
    data["posts"][post_index]["comments"][comment_index]["likes"] += 1
    save_data(data)
    console.print("❤️ Comment liked!")

def create_story(username):
    console.print("[bold cyan]Share your Story[/bold cyan]")
    caption = Prompt.ask("✍ Enter caption")
    data = load_data()
    story = {"user": username, "caption": caption, "likes": 0, "views": 0}
    data["stories"].append(story)
    save_data(data)
    console.print("[green]Story created successfully![/green]")
    return

def view_story(username):
    console.print("[bold cyan]Home - Stories[/bold cyan]")
    data = load_data()
    if not data["stories"]:
        console.print("[yellow]No Stories available![/yellow]")
        return 
    
    
    table = Table(title="Stories")
    table.add_column("Index", justify="center")
    table.add_column("User", style="cyan")
    table.add_column("Caption", style="magenta")
    table.add_column("Likes", justify="center")
    
    for idx, story in enumerate(data["stories"]):
        table.add_row(str(idx), story["user"], story["caption"], str(story["likes"]))
    
    console.print(table)

    while True:
        action = Prompt.ask("[bold yellow]Choose an action: (L)ike, (B)ack[/bold yellow]", choices=["L", "B"])
        if action == "B":
            break
        elif action in ["L"]:
            story_index = Prompt.ask("Enter story index", default="0")
            if not story_index.isdigit() or int(story_index) >= len(data["stories"]):
                console.print("[red]Invalid index![/red]")
                continue
            story_index = int(story_index)
            if action == "L":
                like_story(story_index)

def like_story(story_index):
    data = load_data()
    data["stories"][story_index]["likes"] += 1
    save_data(data)
    console.print("❤️ Story liked!")

def main():
    welcome_animation()
    migrate_data()
    while True:
        console.print("[bold yellow]\nInstagram Terminal[/bold yellow]")
        console.print("1. Register")
        console.print("2. Login")
        console.print("3. Exit")
        choice = Prompt.ask("Choose an option", choices=["1", "2", "3"])
        if choice == "1":
            register()
        elif choice == "2":
            user = login()
            if user:
                # view_posts(user)
                console.print("1. Create Posts")
                console.print("2. View Posts")
                console.print("3. Share a Story")
                console.print("4. View Stories")
                choice = Prompt.ask("Choose an option", choices=["1", "2", "3", "4"])
                if choice == "1":
                    create_post(user)
                elif choice == "2":
                    view_posts(user)
                elif choice == "3":
                    create_story(user)
                elif choice == "4":
                    view_story(user)
        elif choice == "3":
            animated_text("Goodbye! =)")
            break

main()