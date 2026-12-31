# Student Satisfaction Survey Dashboard
Turning data into something non-technical people can use showcasing Python libraries such as Plotly, Dash and Pandas.


At D'Evelyn we believe data informs instruction. We give the 30-question student satisfaction survey every year, but the staff does not do anything with the results from the survey. In the past, we relied on the graphs from Google Sheets, but those built-in graphs are cumbersome and not easily filtered. I took raw Likert-scale data from the student satisfaction survey, designed a dashboard to analyze trends within this survey. Using the dashboard, the middle school staff analyzed homework habits between 7th and 8th grade to see how homework load was distributed between classes based on grade level. This conversation revealed the amount of homework in hours increases significantly from 7th grade to 8th grade.  



**At D’Evelyn, we believe data informs instruction.** Our 30-question student satisfaction survey runs every year, but the results were hard to act on: the built-in Google Sheets graphs were cumbersome and not easy to filter.

I turned the raw Likert-scale responses into a dashboard with charts for all 30 questions, so non-technical staff and administrators can explore trends.


## In use
During a professional development session, middle school staff used the dashboard to compare homework habits in 7th and 8th grade. Students’ self-reported homework hours rose from 7th to 8th grade 

## Built with
Python, pandas, NumPy, Matplotlib, Plotly, Dash, hosted on Render

## Run it
```bash
pip install -r requirements.txt
python app.py   
```
## Link
https://d-evelyn-survey.onrender.com/ 

## Data and privacy
No written student responses, names or ID numbers are included. 

## Next steps and AI use
- Users found the percentages to be hard to understand. A small fix would be to change the title of the x-axis. A larger fix would be to show the equations that were built for the function. 
- AI was used to debug functions, and create the style sheet in Plotly. 
