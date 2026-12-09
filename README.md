# DevLaunchLogic

My app helps developers decide to launch a free-to-play or pay-to-play game by analyzing player published reviews, pricing trends, and concurrent player counts across games within similar genres.

> A course project for **MIST 4600: Computer Programming in Business** at the University of Georgia's Terry College of Business (Fall 2026).

## Problem
Developers and project owners must determine whether a new game should choose a free-to-play or pay-to-play model early in production to support long-term retention and app growth. Making this decision carries high risks and is vulnerable to costly miscalculations of market signals. Creators that decide on a revenue generation strategy that conflicts with player behavior risks underperforming revenue and wasted development.

## What it does
My app answers three questions:
1. **Cost:** What do games in the studio's genre cost, and has that changed over the years?
2. **Concurrent Users:** Which type, free-to-play or pay-to-play, hits the highest peak concurrent user counts?
3. **Reviews:** How do reviews compare between free-to-play or pay-to-play and how should a developer strategically launch based on reviews

## Data
The [Steam Games Dataset](https://www.kaggle.com/datasets/artermiloff/steam-games-dataset) on Kaggle, collected in March 2025. The dataset is shared under the MIT License by its creator, artermiloff. This repo uses `steam_games.csv`, a smaller file made for the course: the 1,000 games with the most reviews.

## Built with
- Python and pandas, in Google Colab
- Google Gemini LLM API

## How to run it
After loading the Steam games dataset, retrieve a Gemini API key from Google AI Studio and add the hidden code to the Colab Secrets tab under the name GOOGLE_API_KEY with enabled notebook access. Type your desired game genre into each function and click **Run all** to generate the market analysis and Gemini's strategy recommendation

## Example output
                            Free Games  Paid Games
Average Reviews               59929.56    92890.67
Median Positive Percentage       80.00       88.50

## AI Use Disclosure
I used Google Gemini to assist with debugging and explaining some code. I wrote the initial functions and modified the code when there were errors. I needed the most help with the last API function to figure out how to combine information from all three functions into one. I also used Gemini to help eliminate the free game cost from the average cost calculation to avoid misrepresenting the typical price of paid games and lowering the average. I worked to understand the purpose of each line and understand every line of code in my final submission.

## APP
https://devlaunchlogic-lfvzuh2twg7hh7dpcxn6wd.streamlit.app/

## Author
Dylan Foley
