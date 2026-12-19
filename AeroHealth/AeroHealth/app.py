from flask import Flask, render_template, jsonify, Response
from engine import build,SENSORS
app=Flask(__name__)
state=build()
@app.get('/')
def home(): return render_template('index.html')
@app.get('/api/fleet')
def fleet():
    f=state['fleet']; cols=['engine','cycle','prediction','health','priority','anomaly','rul']
    return jsonify(source=state['source'],metrics=state['metrics'],fleet=f[cols].round(2).to_dict('records'),importance=state['importance'],sensors=SENSORS)
@app.get('/api/engine/<int:unit>')
def detail(unit):
    d=state['test']; d=d[d.engine==unit]
    if d.empty: return jsonify(error='Unknown engine'),404
    return jsonify(d[['cycle','prediction','health','anomaly']+SENSORS].round(4).to_dict('records'))
@app.get('/export')
def export():
    f=state['fleet'][['engine','cycle','prediction','health','priority','anomaly','rul']].copy(); f.insert(0,'source',state['source'])
    return Response(f.to_csv(index=False),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=aerohealth_report.csv'})
if __name__=='__main__': app.run(port=5000,debug=False)
