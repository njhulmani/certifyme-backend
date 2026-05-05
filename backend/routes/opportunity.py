from flask import Blueprint, request, jsonify
from models import Opportunity
from extensions import db
from flask_jwt_extended import jwt_required, get_jwt_identity

opp_bp = Blueprint('opportunity', __name__)

# Create opportunity route
@opp_bp.route('', methods=['POST'])
@jwt_required()
def create_opportunity():
    data = request.json
    admin_id = get_jwt_identity()

    if not data:
        return {"error": "No data provided"}, 400

    required_fields = [
        "name", "duration", "start_date",
        "description", "skills", "category", "future_opportunities"
    ]

    for field in required_fields:
        if not data.get(field):
            return {"error": f"{field} is required"}, 400

    opp = Opportunity(
        name=data['name'],
        duration=data['duration'],
        start_date=data['start_date'],
        description=data['description'],
        skills=data['skills'],
        category=data['category'],
        future_opportunities=data['future_opportunities'],
        max_applicants=data.get('max_applicants'),
        admin_id=admin_id
    )

    db.session.add(opp)
    db.session.commit()

    return {"message": "Opportunity created"}, 201


# Get all opportunities route
@opp_bp.route('', methods=['GET'])
@jwt_required()
def get_opportunities():
    admin_id = int(get_jwt_identity())

    opps = Opportunity.query.filter_by(admin_id=admin_id).all()

    return jsonify([
        {
            "id": o.id,
            "name": o.name,
            "category": o.category,
            "duration": o.duration,
            "start_date": o.start_date,
            "description": o.description,
            "skills": o.skills,
            "future_opportunities": o.future_opportunities,
            "max_applicants": o.max_applicants
        }
        for o in opps
    ])


# Update opportunity route
@opp_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_opportunity(id):
    data = request.json
    admin_id = int(get_jwt_identity())  

    opp = Opportunity.query.filter_by(id=id, admin_id=admin_id).first()

    if not opp:
        return {"error": "Not found"}, 404

    opp.name = data.get('name', opp.name)
    opp.duration = data.get('duration', opp.duration)
    opp.start_date = data.get('start_date', opp.start_date)
    opp.description = data.get('description', opp.description)
    opp.skills = data.get('skills', opp.skills)
    opp.category = data.get('category', opp.category)
    opp.future_opportunities = data.get('future_opportunities', opp.future_opportunities)
    opp.max_applicants = data.get('max_applicants', opp.max_applicants)

    db.session.commit()

    return {"message": "Updated successfully"}


# Delete opportunity route
@opp_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_opportunity(id):
    admin_id = int(get_jwt_identity())

    opp = Opportunity.query.filter_by(id=id, admin_id=admin_id).first()

    if not opp:
        return {"error": "Not found"}, 404

    db.session.delete(opp)
    db.session.commit()

    return {"message": "Deleted successfully"}