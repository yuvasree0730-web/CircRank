import streamlit as st
import pandas as pd
import time
from pathlib import Path
from algorithms import sort_records
st.set_page_config(page_title='CricRank',page_icon='🏏',layout='wide')
st.title('🏏 CricRank | Cricket Statistics Sorting')
st.caption('Data Structures laboratory • Player analytics and algorithm benchmarking')
base=Path(__file__).parent
upload=st.sidebar.file_uploader('Import verified statistics CSV',type='csv')
try:
    df=pd.read_csv(upload if upload else base/'players.csv')
    required=['Player','Team','Competition','Season','Role','Matches','Runs','Wickets','Batting average','Strike rate','Centuries','Fifties','Sixes','Fours','Highest score','Economy','Bowling average','Five wicket hauls','Catches','Run outs','Stumpings','Match awards','Tournament awards','Titles','Orange caps','Purple caps']
    if not set(required)<=set(df):raise ValueError('CSV must contain all template columns.')
    df=df[required].copy()
    for c in required[5:]:df[c]=pd.to_numeric(df[c],errors='raise')
    if df[required[:5]].isna().any().any():raise ValueError('Missing identity fields.')
    if df.duplicated(required[:4]).any():raise ValueError('Duplicate player/team/competition/season rows.')
except Exception as e:st.error(str(e));st.stop()
if upload is None:st.warning('DEMO DATA — fictional players and statistics. Import verified CSV for real analysis.')
else:st.info('User-imported statistics; accuracy has not been independently verified.')
st.sidebar.download_button('Download CSV template', (base/'players.csv').read_bytes(),'players.csv')
competition=st.sidebar.selectbox('Competition',df.Competition.unique())
d=df[df.Competition==competition]
season=st.sidebar.selectbox('Season / career scope',d.Season.unique())
d=d[d.Season==season]
team=st.sidebar.selectbox('Team',['All']+list(d.Team.unique()))
role=st.sidebar.selectbox('Role',['All']+list(d.Role.unique()))
if team!='All':d=d[d.Team==team]
if role!='All':d=d[d.Role==role]
query=st.sidebar.text_input('Search player (linear search)')
d=d[d.Player.map(lambda x:query.casefold() in str(x).casefold())]
groups={'Batting':['Runs','Batting average','Strike rate','Centuries','Fifties','Sixes','Fours','Highest score'],'Bowling':['Wickets','Economy','Bowling average','Five wicket hauls'],'Fielding':['Catches','Run outs','Stumpings'],'Achievements':['Match awards','Tournament awards','Titles','Orange caps','Purple caps']}
category=st.sidebar.radio('Statistics category',list(groups))
key=st.sidebar.selectbox('Sort by',groups[category]); descending=st.sidebar.radio('Order',['Highest first','Lowest first'],index=int(key in ['Economy','Bowling average']))=='Highest first'
algos=['Bubble','Selection','Insertion','Merge','Quick','Heap']; algo=st.sidebar.selectbox('Sorting algorithm',algos,index=3)
minimum=st.sidebar.number_input('Minimum matches',min_value=0,value=1)
d=d[d.Matches>=minimum].dropna(subset=[key]); rows=d.to_dict('records')
if not rows:st.warning('No eligible records.');st.stop()
start=time.perf_counter_ns(); result, comparisons=sort_records(rows,key,algo,descending); elapsed=(time.perf_counter_ns()-start)/1e6
ranked=pd.DataFrame(result); ranked.insert(0,'Position',range(1,len(ranked)+1))
a,b,c=st.columns(3);a.metric('Eligible records',len(rows));b.metric('Comparisons',comparisons);c.metric('Sort time',f'{elapsed:.3f} ms')
t1,t2,t3=st.tabs(['Leaderboard','Player comparison','Algorithm lab'])
with t1:
    st.subheader(f'{competition} • {season} • {key}')
    st.dataframe(ranked[['Position','Player','Team','Role','Matches']+groups[category]],hide_index=True,use_container_width=True)
    st.bar_chart(ranked.head(10).set_index('Player')[key]);st.download_button('Export sorted records',ranked.to_csv(index=False),'ranked.csv')
with t2:
    names=st.multiselect('Select players',ranked.Player.unique(),default=list(ranked.Player.unique()[:2]))
    st.dataframe(ranked[ranked.Player.isin(names)][['Player','Team']+groups[category]],hide_index=True)
with t3:
    st.write('Same input and sort direction for all six custom algorithms. Median of three runs; timings vary by device.')
    if st.button('Benchmark algorithms'):
        report=[]
        for method in algos:
            times=[]
            for _ in range(3):
                t=time.perf_counter_ns(); output,n=sort_records(rows,key,method,descending);times.append((time.perf_counter_ns()-t)/1e6)
            report.append({'Algorithm':method,'Milliseconds':sorted(times)[1],'Comparisons':n,'Correct': [x[key] for x in output]==sorted([x[key] for x in rows],reverse=descending)})
        st.dataframe(pd.DataFrame(report),hide_index=True);st.bar_chart(pd.DataFrame(report).set_index('Algorithm')['Milliseconds'])
    st.markdown('Bubble / Selection / Insertion: O(n²) average. Merge / Heap: O(n log n). Quick: O(n log n) average, O(n²) worst case.')
