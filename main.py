import time
import sys
import json
from rich.console import Console
from rich.text import Text
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
import re

console = Console()
DB_FILE = "database.json"

def load_data():
    try:
        with open(DB_FILE, "r") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {"users": {}, "posts": [], "stories": []}
    
    data.setdefault("users", {})
    data.setdefault("posts", [])
    data.setdefault("stories", [])
    
    for username, user_data in data["users"].items():
        user_data.setdefault("password", "")
        user_data.setdefault("email", "")
        user_data.setdefault("bio", "")
        user_data.setdefault("followers", [])
        user_data.setdefault("following", [])
        user_data.setdefault("follow_requests", [])
        user_data.setdefault("direct_messages", [])
        user_data.setdefault("chats", {})
        user_data.setdefault("blocked_users", [])
        user_data.setdefault("my posts", [])
        user_data.setdefault("saved posts", [])
    
    for i, post in enumerate(data["posts"]):
        post.setdefault("id", i)
    
    return data

def save_data(data):
    try:
        with open(DB_FILE, "w") as f:
            json.dump(data, f, indent=4)
    except IOError as e:
        console.print(f"[red]Error saving data: {e}[/red]")

def migrate_data():
    data = load_data()
    
    for post in data["posts"]:
        for comment in post.get("comments", []):
            comment.setdefault("likes", 0)
    
    for story in data["stories"]:
        story.setdefault("views", 0)
        story.setdefault("likes", 0)
    
    for user_data in data["users"].values():
        user_data.setdefault("followers", [])
        user_data.setdefault("following", [])
        user_data.setdefault("follow_requests", [])
        user_data.setdefault("direct_messages", [])
        user_data.setdefault("my posts", [])
        user_data.setdefault("saved posts", [])
    save_data(data)

def animated_text(text, delay=0.05):
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def welcome_animation():
    console.clear()
    text = "\n\nWelcome to Persian Instagram (〃￣︶￣)人(￣︶￣〃)"
    animated_text(text, 0.05)
    time.sleep(1)
    console.clear()

def is_valid_email(email):
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return re.match(pattern, email) is not None

def register():
    console.print("[bold cyan]Sign Up[/bold cyan]")
    
    email = Prompt.ask("📧 Enter Email")
    if not is_valid_email(email):
        console.print("[red]Invalid Email format! Please enter a valid email.[/red]")
        return
    
    username = Prompt.ask("👤 Enter username")
    if not username.isalnum():
        console.print("[red]Username can only contain letters and numbers![/red]")
        return
    
    password = Prompt.ask("🔒 Enter password", password=True)
    if len(password) < 6:
        console.print("[red]Password must be at least 6 characters![/red]")
        return
    
    bio = Prompt.ask("📝 Enter your Biography(optional)")

    data = load_data()
    
    if username in data["users"]:
        console.print("[red]Username already exists![/red]")
        return
    
    data["users"][username] = {
        "password": password,
        "email": email,
        "bio" : bio,
        "followers": [],
        "following": [],
        "follow_requests": [],
        "direct_messages": []
    }
    
    save_data(data)
    console.print("[green]Registration successful![/green]")

def login():
    console.print("[bold cyan]Log In[/bold cyan]")
    username = Prompt.ask("👤 Username")
    password = Prompt.ask("🔒 Password", password=True)
    
    data = load_data()
    user_data = data["users"].get(username)
    
    if not user_data or user_data["password"] != password:
        console.print("[red]Invalid Username or Password![/red]")
        return None
    
    console.print(f"✔️ Welcome back, [bold cyan]{username}[/bold cyan]!", style="bold green")
    return username

def create_post(username):
    console.print("[bold cyan]Create a Post[/bold cyan]")
    caption = Prompt.ask("✍️ Enter caption")
    
    data = load_data()
    post = {
        "user": username,
        "caption": caption,
        "content": caption,
        "likes": 0,
        "comments": []
    }
    
    data["posts"].append(post)
    data["users"][username]["my posts"].append(post)

    save_data(data)
    console.print("[green]Post created successfully![/green]")

def send_post_to_followers(username, post):
    data = load_data()
    user_data = data["users"].get(username, {})
    followers = user_data.get("followers", [])
    
    if not followers:
        console.print("ℹ️ [yellow]You have no followers to send this post to![/yellow] 👥")
        return
    
    console.print("👥 [bold cyan]✨ Select Followers to Send Post ✨[/bold cyan] 👥")
    table = Table(title="🌟 Your Followers 🌟", style="cyan")
    table.add_column("🔢 Index", style="bold cyan", justify="center")
    table.add_column("👤 Username", style="bold magenta")
    
    for idx, follower in enumerate(followers):
        table.add_row(str(idx + 1), follower)
    
    console.print(table)
    
    selected_indices = Prompt.ask(
        "📩 Enter follower numbers to send (e.g. 1,3,5) or 'A' for all, 'B' to cancel",
        default="B"
    )
    
    if selected_indices.upper() == "B":
        return
    elif selected_indices.upper() == "A":
        selected_followers = followers
    else:
        try:
            indices = [int(i.strip()) - 1 for i in selected_indices.split(",")]
            selected_followers = [followers[i] for i in indices if 0 <= i < len(followers)]
            
            if not selected_followers:
                console.print("❌ [red]No valid followers selected![/red]")
                return
        except (ValueError, IndexError):
            console.print("❌ [red]Invalid selection format! Use comma-separated numbers.[/red]")
            return
    
    for follower in selected_followers:
        if follower in data["users"]:

            data["users"][follower].setdefault("direct_messages", []).append({
                "type": "post",
                "from": username,
                "post_id": post["id"],
                "content": post["content"],
                "likes": post["likes"],
                "timestamp": time.time()
            })
    
    save_data(data)
    
    if len(selected_followers) == 1:
        console.print(f"✅ [green]Post sent to {selected_followers[0]}![/green] 📤")

    else:
        console.print(f"✅ [green]Post sent to {len(selected_followers)} followers![/green] 📤")

def save_posts(post , username):
    data = load_data()
    post_to_save = {
        "user": post["user"],
        "content": post["content"],
        "likes" : post["likes"],
        "comments" : post["comments"] 
    }
    data["users"][username]["saved posts"].append(post_to_save)
    console.print("📎 Post saved!")
    save_data(data)

def view_posts(username):
    console.print("[bold cyan]Home - Posts[/bold cyan]")
    data = load_data()
    
    if not data["posts"]:
        console.print("[yellow]No posts available![/yellow]")
        return
    
    table = Table(title="📜 Posts")
    table.add_column("Index", style="cyan", justify="center")
    table.add_column("User", style="magenta")
    table.add_column("Content", style="green")
    table.add_column("Likes", style="red", justify="center")
    table.add_column("Comments", style="blue", justify="center")
    
    for idx, post in enumerate(data["posts"]):
        table.add_row(
            str(idx),
            post["user"],
            post["content"],
            str(post["likes"]),
            str(len(post["comments"]))
        )
    
    console.print(table)
    
    while True:
        action = Prompt.ask(
            "[bold yellow]Choose an action: (L)ike, (C)omment, (V)iew Comments, (S)end to followers, (Sa)ve post (B)ack[/bold yellow]", 
            choices=["L", "C", "V", "S", "B", "Sa"], 
            default="B"
        )
        
        if action == "B":
            break
            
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
        elif action == "S":
            send_post_to_followers(username, data["posts"][post_index])
        elif action =="Sa":
            post_to_save = data["posts"][post_index]
            save_posts(post_to_save, username)

def like_post(post_index):
    data = load_data()
    data["posts"][post_index]["likes"] += 1
    save_data(data)
    console.print("❤️ Post liked!")

def comment_post(post_index, username):
    comment = Prompt.ask("💬 Enter your comment")
    if not comment.strip():
        console.print("[red]Comment cannot be empty![/red]")
        return
    
    data = load_data()
    data["posts"][post_index]["comments"].append({
        "user": username,
        "text": comment,
        "likes": 0,
        "timestamp": time.time()
    })
    
    save_data(data)
    console.print("💬 Comment added!")

def view_comments(post_index):
    data = load_data()
    comments = data["posts"][post_index].get("comments", [])
    
    if not comments:
        console.print("[yellow]No comments yet![/yellow]")
        return
    
    table = Table(title="💬 Comments")
    table.add_column("Index", justify="center")
    table.add_column("User", style="cyan")
    table.add_column("Comment", style="magenta")
    table.add_column("Likes", justify="center")
    
    for idx, comment in enumerate(comments):
        table.add_row(
            str(idx),
            comment["user"],
            comment["text"],
            str(comment["likes"])
        )
    
    console.print(table)
    
    while True:
        action = Prompt.ask(
            "[bold yellow]Choose an action: (L)ike Comment, (B)ack[/bold yellow]", 
            choices=["L", "B"], 
            default="B"
        )
        
        if action == "B":
            break
            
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
    caption = Prompt.ask("✍️ Enter caption")
    
    data = load_data()
    story = {
        "user": username,
        "caption": caption,
        "content": caption,
        "likes": 0,
        "views": 0,
        "timestamp": time.time()
    }
    
    data["stories"].append(story)
    save_data(data)
    console.print("[green]Story created successfully![/green]")

def view_story(username):
    console.print("[bold cyan]Home - Stories[/bold cyan]")
    data = load_data()
    
    current_time = time.time()
    recent_stories = [
        story for story in data["stories"] 
        if current_time - story.get("timestamp", 0) < 24 * 60 * 60
    ]
    
    if not recent_stories:
        console.print("[yellow]No stories available![/yellow]")
        return
    
    table = Table(title="📖 Stories")
    table.add_column("Index", justify="center")
    table.add_column("User", style="cyan")
    table.add_column("Content", style="magenta")
    table.add_column("Likes", justify="center")
    table.add_column("Views", justify="center")
    
    for idx, story in enumerate(recent_stories):
        table.add_row(
            str(idx),
            story["user"],
            story["content"],
            str(story["likes"]),
            str(story["views"])
        )
    
    console.print(table)
    
    while True:
        action = Prompt.ask(
            "[bold yellow]Choose an action: (L)ike, (V)iew, (B)ack[/bold yellow]", 
            choices=["L", "V", "B"], 
            default="B"
        )
        
        if action == "B":
            break
            
        story_index = Prompt.ask("Enter story index", default="0")
        if not story_index.isdigit() or int(story_index) >= len(recent_stories):
            console.print("[red]Invalid index![/red]")
            continue
            
        story_index = int(story_index)
        
        if action == "L":
            like_story(story_index)
        elif action == "V":
            view_story_details(story_index)

def like_story(story_index):
    data = load_data()
    data["stories"][story_index]["likes"] += 1
    save_data(data)
    console.print("❤️ Story liked!")

def view_story_details(story_index):
    data = load_data()
    data["stories"][story_index]["views"] += 1
    save_data(data)
    
    story = data["stories"][story_index]
    console.print(Panel(
        f"[bold]{story['user']}[/bold]\n\n{story['content']}\n\n"
        f"👍 Likes: {story['likes']} | 👀 Views: {story['views']}",
        title="📖 Story Details"
    ))

def home(username):
    while True:
        console.print("\n[bold cyan]Home Menu[/bold cyan]")
        console.print("1. 📝 Create Post")
        console.print("2. 📜 View Posts")
        console.print("3. 📖 Share a Story")
        console.print("4. 🎥 View Stories")
        console.print("5. 🔍 Search Users")
        console.print("6. 📩 View Follow Requests")
        console.print("7. 💬 Direct Messages")
        console.print("8. 🚪 Back")
        
        choice = Prompt.ask("Choose an option", choices=["1", "2", "3", "4", "5", "6", "7", "8"])
        
        if choice == "1":
            create_post(username)
        elif choice == "2":
            view_posts(username)
        elif choice == "3":
            create_story(username)
        elif choice == "4":
            view_story(username)
        elif choice == "5":
            search_users(username)
        elif choice == "6":
            view_follow_requests(username)
        elif choice == "7":
            direct_messages(username)
        elif choice == "8":
            break

def direct_messages(username):
    data = load_data()
    user_data = data["users"].get(username, {})
    
    following = user_data.get("following", [])
    mutual_follows = [
        user for user in following 
        if username in data["users"].get(user, {}).get("following", [])
    ]
    
    if not mutual_follows:
        console.print("[yellow]No mutual follows to chat with![/yellow]")
        return
    
    console.print("[bold cyan]💬 Direct Messages[/bold cyan]")
    table = Table(title="People You Can Chat With")
    table.add_column("Index", style="cyan", justify="center")
    table.add_column("Username", style="magenta")
    
    for idx, user in enumerate(mutual_follows):
        table.add_row(str(idx + 1), user)
    
    console.print(table)
    
    while True:
        choice = Prompt.ask(
            "Enter user index to chat or (B)ack",
            choices=[str(i+1) for i in range(len(mutual_follows))] + ["B"],
            default="B"
        )
        
        if choice == "B":
            break
            
        selected_user = mutual_follows[int(choice) - 1]
        start_chat(username, selected_user)


def send_post_to_followers(username, post):
    data = load_data()
    user_data = data["users"].get(username, {})
    followers = user_data.get("followers", [])
    
    if not followers:
        console.print("ℹ️ [yellow]You have no followers to send this post to![/yellow] 👥")
        return
    
    console.print("👥 [bold cyan]✨ Select Followers to Send Post ✨[/bold cyan] 👥")
    table = Table(title="🌟 Your Followers 🌟", style="cyan")
    table.add_column("🔢 Index", style="bold cyan", justify="center")
    table.add_column("👤 Username", style="bold magenta")
    
    for idx, follower in enumerate(followers):
        table.add_row(str(idx + 1), follower)
    
    console.print(table)
    
    selected_indices = Prompt.ask(
        "📩 Enter follower numbers to send (e.g. 1,3,5) or 'A' for all, 'B' to cancel",
        default="B"
    )
    
    if selected_indices.upper() == "B":
        return
    elif selected_indices.upper() == "A":
        selected_followers = followers
    else:
        try:
            indices = [int(i.strip()) - 1 for i in selected_indices.split(",")]
            selected_followers = [followers[i] for i in indices if 0 <= i < len(followers)]
            
            if not selected_followers:
                console.print("❌ [red]No valid followers selected![/red]")
                return
        except (ValueError, IndexError):
            console.print("❌ [red]Invalid selection format! Use comma-separated numbers.[/red]")
            return
    
    timestamp = time.time()
    
    for follower in selected_followers:
        if follower in data["users"]:
            if follower not in data["users"][username]["chats"]:
                data["users"][username]["chats"][follower] = []
            
            data["users"][username]["chats"][follower].append({
                "type": "post",
                "sender": username,
                "post_id": post["id"],
                "content": post["content"],
                "likes": post["likes"],
                "timestamp": timestamp
            })
            
            if username not in data["users"][follower]["chats"]:
                data["users"][follower]["chats"][username] = []
            
            data["users"][follower]["chats"][username].append({
                "type": "post",
                "sender": username,
                "post_id": post["id"],
                "content": post["content"],
                "likes": post["likes"],
                "timestamp": timestamp
            })
    
    save_data(data)
    
    if len(selected_followers) == 1:
        console.print(f"✅ [green]Post sent to {selected_followers[0]}![/green] 📤")
    else:
        console.print(f"✅ [green]Post sent to {len(selected_followers)} followers![/green] 📤")


def start_chat(user1, user2):
    data = load_data()

    for user in [user1, user2]:
        if "chats" not in data["users"][user]:
            data["users"][user]["chats"] = {}
        if user2 not in data["users"][user1]["chats"]:
            data["users"][user1]["chats"][user2] = []
        if user1 not in data["users"][user2]["chats"]:
            data["users"][user2]["chats"][user1] = []
    
    console.print(f"\n💬 [bold green]Chat with {user2}[/bold green] 💬")
    console.print("ℹ️ [yellow]Type your message or '/exit' to end chat[/yellow] ✏️")
    
    chat_history = data["users"][user1]["chats"][user2]
    
    if chat_history:
        console.print("\n📜 [bold]Chat History:[/bold] 📜")
        for msg in chat_history:
            sender = "You" if msg["sender"] == user1 else user2
            time_str = time.strftime('%Y-%m-%d %H:%M', time.localtime(msg["timestamp"]))
            
            if msg.get("type") == "post":
                console.print(f"\n[cyan]{sender}[/cyan] ⏰ ({time_str}):")
                console.print(Panel(
                    f"[bold magenta]📢 Shared Post[/bold magenta]\n\n"
                    f"{msg['content']}\n\n"
                    f"❤️ [red]Likes: {msg['likes']}[/red]",
                    style="cyan"
                ))
            else:
                console.print(f"[cyan]{sender}[/cyan] ⏰ ({time_str}): 💬 {msg['message']}")
    else:
        console.print("ℹ️ [yellow]No messages yet. Start chatting![/yellow] ✨")
    
    while True:
        message = Prompt.ask(f"✉️ To {user2}")
        
        if message.lower() == '/exit':
            break
            
        if not message.strip():
            console.print("❌ [red]Message cannot be empty![/red]")
            continue
        
        timestamp = time.time()
        new_msg = {
            "sender": user1,
            "message": message,
            "timestamp": timestamp
        }
        
        data["users"][user1]["chats"][user2].append(new_msg)
        data["users"][user2]["chats"][user1].append(new_msg)
        save_data(data)
        
        console.print(f"✅ [green]Message sent to {user2}![/green] 📤")

# mehrshad =)
