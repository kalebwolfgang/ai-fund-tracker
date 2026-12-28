src=open('/home/claude/an/tl.py').read().split("ALL=F;")[0]; exec(src)
pickle.dump(E,open('/home/claude/long/E.pkl','wb')); pickle.dump((CAT,CR,F,th_),open('/home/claude/long/CAT.pkl','wb'))
