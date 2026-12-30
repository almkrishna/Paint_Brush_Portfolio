/* =====================================================================
   Everything you'd edit lives here: words, links, projects, colours.
   ===================================================================== */
const repo = name => `https://github.com/almkrishna/${name}`;

window.SITE = {
  email: 'mailto:almkrishna1@gmail.com',
  linkedin: 'https://www.linkedin.com/in/almkrishna/',
  github: 'https://github.com/almkrishna',
  game: 'https://duelyard.vercel.app',
  brushes: 12,            // how many work on the page (the sunset calls in more)
  swarm: 42,              // how many extra arrive for the sunset
};

/* Tubes of paint. Each letter or stroke is loaded with three of these. */
window.PAINT = {
  canvas: '#F1F2F0', blue: '#1C2FD0', blueLight: '#3E63FF', blueDeep: '#101A86',
  halo: ['#6FA8FF', '#8FC0FF', '#4A86F0'],   // the circle behind the portrait
  yellow: '#FFC20E', yellowLight: '#FFDE45', orange: '#FF8A12',
  red: '#E5391B', redLight: '#FF6A3C', redDeep: '#A81C10',
  green: '#0B7F5C', rose: '#D22B66', violet: '#6432C4',
  white: '#FBFBF7', graphite: '#3A3A42',
};

/* id must match a picture made by tools/prepare_pictures.py. With video: true, media/<id>.mp4 plays on hover.
   steps and tools explain how a data project works. live shows the web address on the card. play turns it into the big yellow card with a button. */
window.GROUPS = [
  { title: 'Data engineering projects', text: 'Each one starts with raw data and ends with something people can use. Here is what happens in between.', live: false },
  { title: 'Live apps you can try', text: 'I built and hosted these two. They open right in your browser.', live: true },
];

window.WORK = [
  { id: 'data-warehouse', title: 'SQL Data Warehouse', url: repo('sql_datawarehouse_project'), note: 'On GitHub',
    text: 'Messy sales files turned into one clean database that reports can rely on.',
    steps: [['Load', 'Six CSV files, about 116,000 rows, are stored exactly as they arrive (bronze).'],
      ['Clean', 'SQL procedures remove duplicate customers, fix broken dates and prices, and standardise names and codes (silver).'],
      ['Shape', 'One sales table linked to customers and products, ready for reports (gold).']],
    tools: 'SQL, stored procedures, ETL, star schema, data quality checks' },
  { id: 'genquery', title: 'GenQuery', url: repo('GenQuery'), note: 'On GitHub', video: true,
    text: 'Ask your data files a question in plain language and get an answer you can check.',
    steps: [['Load', 'CSV, Excel or Parquet files become database tables on your own computer.'],
      ['Ask', 'AI writes the SQL. Every query is checked for safety before it runs.'],
      ['Answer', 'You get a summary, a chart, the full table and the SQL behind it.']],
    tools: 'Python, FastAPI, DuckDB, Gemini, TypeScript' },
  { id: 'ipl-dashboard', title: 'IPL Power BI Dashboard', url: repo('PowerBI-IPL-Dashboard'), note: 'On GitHub',
    text: 'Fifteen seasons of cricket, ball by ball, in one report.',
    steps: [['Load', '950 matches and 225,954 deliveries go into two SQL tables.'],
      ['Measure', 'Runs, wickets, strike rates, bowling economy and toss results.'],
      ['Show', 'A Power BI report with title winners, top scorers and top wicket takers by season.']],
    tools: 'SQL, Power BI' },
  { id: 'customer-segments', title: 'Customer Segmentation', url: repo('FM-Segmentation-Customer-Behavior-Analysis-with-SQL'), note: 'On GitHub',
    text: 'Which shoppers are loyal, and which ones are slipping away?',
    steps: [['Load', '541,909 rows of online shop sales, covering a year of orders.'],
      ['Score', 'SQL scores every customer on how recently, how often and how much they buy (RFM).'],
      ['Group', '4,372 customers land in nine groups, from Champions to Lost, so marketing knows who to talk to.']],
    tools: 'SQL, CTEs, window functions, RFM analysis' },
  { id: 'duelyard', title: 'Duelyard', url: 'https://duelyard.vercel.app', note: 'Live now', live: 'duelyard.vercel.app', play: 'Explore and play', video: true,
    text: 'Go on, try it. Explore eight small worlds, pick a game and challenge a friend. It is free and runs in your browser.' },
  { id: 'tasky', title: 'Tasky', url: 'https://tasky-topaz-two.vercel.app', note: 'Live now', live: 'tasky-topaz-two.vercel.app', video: true,
    text: 'A task manager where every change is animated. It works offline, with no sign-up.' },
];

window.STORY = [
  { year: '2022', title: 'Started studying computer science', text: 'A B.Tech at JNTUA College of Engineering, Kalikiri.' },
  { year: 'May 2025', title: 'Interned at CodTech IT Solutions', text: 'Python Full Stack Developer Intern. I analysed live weather data from an API and turned sales files into PDF reports.' },
  { year: 'Dec 2025', title: 'Joined Pentagon Space', text: 'Data Analyst Intern in Bengaluru. I automated data work in Python and got MySQL queries running about twice as fast.' },
  { year: 'Freelance', title: 'Fixed slow SQL for clients', text: 'I tracked down the slow queries in client projects and made them faster and more reliable.' },
  { year: '2026', title: 'Finished my degree', text: 'I graduated in computer science and completed my internship in July.' },
  { year: 'Now', title: 'Associate Trainee at EverestDX', text: 'In Hyderabad since September 2026. I mostly work with Python, PySpark, Airflow, Iceberg and SQL.' },
];
