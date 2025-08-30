from flask import Blueprint, render_template, request
from Agent.monitoring_agent import get_monitoring_comparison

monitoring_bp = Blueprint('monitoring_bp', __name__)

@monitoring_bp.route('/monitoring_graph', methods=['POST'])
def monitoring_graph():
    data = request.get_json()
    month1 = int(data.get('month1'))
    year1 = int(data.get('year1'))
    month2 = int(data.get('month2'))
    year2 = int(data.get('year2'))
    result = get_monitoring_comparison(month1, year1, month2, year2)
    return render_template('monitoring_graph.html', result=result)
