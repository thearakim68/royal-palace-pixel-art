# Phnom Penh, after sunset
from night import render

def pullback(t):
    u = (t - 2) / 18
    u = min(1, max(0, u))
    return u*u*(3 - 2*u)

def scene(city, t):
    move = pullback(t)
    zoom = 3.6 * 0.09**move

    city.sky(t)
    city.stars(t, 15.6, 34.2)
    city.palace(t)
    city.people(t)
    city.lanterns(t)
    city.river(t)
    city.boats(t)
    city.cruise(t, zoom)

if __name__ == "__main__":
    render(scene)
