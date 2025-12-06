import pandas as pd
import random

# CONFIGURATION
num_influencers = 300

# --- UPDATED: MAXIMIZED NICHE LIST ---
niches = ['Fashion', 'Beauty', 'Food', 'Tech', 'Fitness', 'Travel', 'Lifestyle', 'Gaming', 'Education', 'Business', 'Comedy']

cities = ['Lahore', 'Karachi', 'Islamabad', 'Peshawar', 'Multan', 'Faisalabad', 'Quetta', 'Sialkot', 'Gujranwala', 'Hyderabad']
platforms = ['Instagram', 'TikTok', 'YouTube', 'Facebook', 'LinkedIn']

# Names
male_names = ['Bilal', 'Omar', 'Saad', 'Ali', 'Ahmed', 'Hamza', 'Usman', 'Fahad', 'Hassan', 'Zain', 'Rizwan']
female_names = ['Ayesha', 'Zainab', 'Fatima', 'Hira', 'Sara', 'Zara', 'Mahnoor', 'Sana', 'Mariam', 'Noor', 'Komal']
last_names = ['Khan', 'Ahmed', 'Ali', 'Malik', 'Sheikh', 'Butt', 'Raja', 'Shah', 'Hussain', 'Baig', 'Niazi', 'Chaudhry']

data = []

print("Generating maximized data... Please wait.")

for i in range(1, num_influencers + 1):
    gender = random.choice(['Male', 'Female'])
    fname = random.choice(male_names) if gender == 'Male' else random.choice(female_names)
    lname = random.choice(last_names)
    full_name = f"{fname} {lname}"
    handle = f"@{fname.lower()}_{lname.lower()}_{random.randint(1,99)}"
    
    niche = random.choice(niches)
    city = random.choice(cities)
    platform = random.choice(platforms)
    
    followers = random.randint(10000, 1000000)
    
    if followers < 50000:
        engagement = round(random.uniform(4.0, 9.0), 1)
        rate = random.randint(3000, 15000)
    elif followers < 500000:
        engagement = round(random.uniform(2.5, 6.0), 1)
        rate = random.randint(15000, 80000)
    else:
        engagement = round(random.uniform(1.2, 3.5), 1)
        rate = random.randint(80000, 500000)

    authenticity = random.randint(75, 99)
    age_group = random.choice(['Gen-Z (18-24)', 'Millennials (25-40)', 'All Ages'])
    
    # Placeholder Image
    image_url = f"https://placehold.co/200x200?text={fname[0]}"

    data.append([i, handle, full_name, gender, followers, engagement, niche, city, platform, rate, authenticity, age_group, image_url])

df = pd.DataFrame(data, columns=['ID', 'Handle', 'Name', 'Gender', 'Followers', 'Engagement', 'Niche', 'City', 'Platform', 'Rate', 'Authenticity', 'Age_Group', 'Image'])

df.to_csv("influencers.csv", index=False)
print(f"✅ Successfully generated {num_influencers} influencers with ALL niches!")