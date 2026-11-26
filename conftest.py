import copy
import pytest
from server import app, clubs, competitions, bookings_tracker

@pytest.fixture
def client():
    """Client Flask + reset COMPLET des données avant et après chaque test."""
    app.config['TESTING'] = True
    
    snapshot_clubs = copy.deepcopy(clubs)
    snapshot_comp = copy.deepcopy(competitions)
    snapshot_tracker = copy.deepcopy(bookings_tracker)

    with app.test_client() as client:
        yield client

    # Restauration de l'état initial
    clubs.clear()
    clubs.extend(snapshot_clubs)
    competitions.clear()
    competitions.extend(snapshot_comp)
    bookings_tracker.clear()
    bookings_tracker.update(snapshot_tracker)

@pytest.fixture
def club_points():
    def _get(name):
        for c in clubs:
            if c['name'] == name:
                return int(c['points'])
        raise KeyError(name)
    return _get

@pytest.fixture
def comp_places():
    def _get(name):
        for c in competitions:
            if c['name'] == name:
                return int(c['numberOfPlaces'])
        raise KeyError(name)
    return _get