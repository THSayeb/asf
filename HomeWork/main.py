import time
import pandas as pd
from textblob import TextBlob
from colorama import init, Fore

init(autoreset=True)

# Load the dataset
try:
    df = pd.read_csv("imdb_top_1000.csv")
except FileNotFoundError:
    print(Fore.RED + "Error: The file 'imdb_top_1000.csv' was not found.")
    raise SystemExit

# Extract unique genres
genres = sorted({g.strip() for gs in df["Genre"].dropna().str.split(",") for g in gs})

def dots():
    """Print animated dots"""
    for _ in range(3):
        print(Fore.YELLOW + ".", end="", flush=True)
        time.sleep(0.5)
    print()

def sentiment_emoji(polarity):
    """Return sentiment with emoji based on polarity"""
    if polarity > 0:
        return "Positive 🥰"
    elif polarity < 0:
        return "Negative 😡"
    else:
        return "Neutral 😊"

def recommend(genre=None, mood=None, rating=None, n=5):
    """Recommend movies based on genre, mood, and rating"""
    filtered_df = df.copy()
    
    # Filter by genre
    if genre:
        filtered_df = filtered_df[filtered_df["Genre"].str.contains(genre, case=False, na=False)]
    
    # Filter by rating
    if rating is not None:
        filtered_df = filtered_df[filtered_df["IMDB_Rating"] >= rating]
    
    if filtered_df.empty:
        return "No suitable movie recommendations found."
    
    # Analyze mood if provided
    need_positive = False
    if mood:
        mood_polarity = TextBlob(mood).sentiment.polarity
        need_positive = mood_polarity >= 0
    
    # Shuffle the dataframe
    filtered_df = filtered_df.sample(frac=1).reset_index(drop=True)
    
    recommendations = []
    for _, row in filtered_df.iterrows():
        overview = row.get("Overview")
        if pd.isna(overview):
            continue
        
        # Analyze sentiment of movie overview
        polarity = TextBlob(overview).sentiment.polarity
        
        # Match with mood if needed
        if (not need_positive) or polarity >= 0:
            recommendations.append((row["Series_Title"], polarity, row["IMDB_Rating"], row["Genre"]))
            if len(recommendations) == n:
                break
    
    return recommendations if recommendations else "No suitable movie recommendations found."

def display_recommendations(recommendations, name):
    """Display movie recommendations with details"""
    print(Fore.YELLOW + f"\n🎬 AI-Analyzed Movie Recommendations for {name}:")
    print("-" * 60)
    
    for i, (title, polarity, rating, genre) in enumerate(recommendations, 1):
        print(f"{Fore.CYAN}{i}. 🎉 {Fore.WHITE}{title}")
        print(f"   {Fore.GREEN}IMDB Rating: {rating} ⭐")
        print(f"   {Fore.MAGENTA}Genre: {genre}")
        print(f"   {Fore.YELLOW}Sentiment: {sentiment_emoji(polarity)} (Polarity: {polarity:.2f})")
        print()

def get_genre():
    """Get genre from user"""
    print(Fore.GREEN + "\nAvailable Genres:")
    for i, g in enumerate(genres, 1):
        print(f"{Fore.CYAN}{i}. {g}")
    print()
    
    while True:
        choice = input(Fore.YELLOW + "Enter genre number or name: ").strip()
        
        # Check if input is a number
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(genres):
                return genres[idx]
        
        # Check if input is a genre name
        choice_title = choice.title()
        if choice_title in genres:
            return choice_title
        
        print(Fore.RED + "Invalid input. Please try again.\n")

def get_rating():
    """Get minimum IMDB rating from user"""
    while True:
        choice = input(Fore.YELLOW + "Enter minimum IMDB rating (7.6-9.3) or 'skip': ").strip()
        
        if choice.lower() == "skip":
            return None
        
        try:
            rating = float(choice)
            if 7.6 <= rating <= 9.3:
                return rating
            else:
                print(Fore.RED + "Rating out of range. Please enter between 7.6 and 9.3.\n")
        except ValueError:
            print(Fore.RED + "Invalid input. Please enter a number or 'skip'.\n")

# Main program
print(Fore.BLUE + "=" * 60)
print(Fore.BLUE + "🎥 Welcome to your Personal Movie Recommendation Assistant! 🎥")
print(Fore.BLUE + "=" * 60)

# Get user name
name = input(Fore.YELLOW + "\nWhat's your name? ").strip()
print(f"\n{Fore.GREEN}Great to meet you, {name}! 👋")
print(Fore.BLUE + "\nLet's find the perfect movie for you!\n")

# Get preferences
genre = get_genre()
mood = input(Fore.YELLOW + "How do you feel today? (Describe your mood): ").strip()

print(Fore.BLUE + "\nAnalyzing your mood", end="", flush=True)
dots()

# Analyze mood
mood_polarity = TextBlob(mood).sentiment.polarity
if mood_polarity > 0:
    mood_desc = "positive 😊"
elif mood_polarity < 0:
    mood_desc = "negative 😔"
else:
    mood_desc = "neutral 😐"

print(f"{Fore.GREEN}Your mood is {mood_desc} (Polarity: {mood_polarity:.2f})")

# Get rating preference
rating = get_rating()

# Find recommendations
print(f"{Fore.BLUE}\nFinding movies for {name}", end="", flush=True)
dots()

recommendations = recommend(genre=genre, mood=mood, rating=rating, n=5)

# Display recommendations
if isinstance(recommendations, str):
    print(Fore.RED + "\n" + recommendations + "\n")
else:
    display_recommendations(recommendations, name)

# Ask for more recommendations
while True:
    again = input(Fore.YELLOW + "\nWould you like more recommendations? (yes/no): ").strip().lower()
    
    if again == "no":
        print(Fore.GREEN + f"\n🎉 Enjoy your movie picks, {name}! Happy watching! 🍿\n")
        break
    elif again == "yes":
        print(f"{Fore.BLUE}\nFinding more movies for {name}", end="", flush=True)
        dots()
        more_recs = recommend(genre=genre, mood=mood, rating=rating, n=5)
        if isinstance(more_recs, str):
            print(Fore.RED + "\n" + more_recs + "\n")
        else:
            display_recommendations(more_recs, name)
    else:
        print(Fore.RED + "Invalid choice. Please enter 'yes' or 'no'.\n")