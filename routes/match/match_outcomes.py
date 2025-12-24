from flask import request, jsonify
from models import Match, Score, db

from . import match_bp

@match_bp.route('/matches/<int:match_id>/outcome', methods=['POST'])
def set_match_outcome(match_id):
    data = request.get_json() or {}
    outcome = data.get('outcome')
    winner_id = data.get('winner_team_id')
    reason = data.get('reason')

    if not all([outcome, winner_id]):
        return jsonify({'error': 'outcome and winner_id are required'}), 400

    if outcome not in ('walkover', 'forfeit', 'bye'):
        return jsonify({'error': 'Unsupported outcome'}), 400

    match = Match.query.get_or_404(match_id)
    if winner_id not in (match.team1_id, match.team2_id):
        return jsonify({'error': 'winner_team_id must be team1 or team2 for this match'}), 400

    match.outcome = outcome
    match.outcome_reason = reason
    match.is_final = True
    match.winner_team_id = winner_id

    # Ensure score rows exist
    # Winner score (canonical)
    winner_score = Score.query.filter_by(match_id=match.id, team_id=winner_id).first()
    loser_id = match.team1_id if winner_id == match.team2_id else match.team2_id
    loser_score = Score.query.filter_by(match_id=match.id, team_id=loser_id).first()

    if not winner_score:
        winner_score = Score(match_id=match.id, team_id=winner_id, score=11, tournament_id=match.tournament_id)
        db.session.add(winner_score)
    else:
        winner_score.score = 11

    if not loser_score:
        loser_score = Score(match_id=match.id, team_id=loser_id, score=0, tournament_id=match.tournament_id)
        db.session.add(loser_score)
    else:
        loser_score.score = 0

    db.session.commit()

    # Optionally reuse existing socket emission code to notify frontend
    # e.g., emit_score_update(match_id)

    return jsonify({'message': 'Match marked as walkover', 'match_id': match.id}), 200