#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 VÉRIFICATION DATA LEAKAGE - Musique & Gains
Vérifie si la musique ou les gains incluent la course actuelle.
"""

import json
import os
import re

DOSSIER_COURSES = r'C:\Users\sadek\OneDrive\Bureau\Opus_V961_Test\mes_courses_final'

def parser_musique(musique_str):
    """Parse la musique et retourne la liste des places."""
    if not musique_str:
        return []

    # Enlever les parenthèses
    musique = re.sub(r'\(.*?\)', '', musique_str)

    courses = []
    i = 0
    while i < len(musique):
        if musique[i].isdigit():
            j = i
            while j < len(musique) and musique[j].isdigit():
                j += 1
            courses.append(int(musique[i:j]))
            i = j
        elif musique[i] in ['a', 'A']:
            courses.append(1)
            i += 1
        elif musique[i] in ['d', 'D']:
            courses.append(0)
            i += 1
        elif musique[i] in ['h', 'H']:
            courses.append(-1)
            i += 1
        else:
            i += 1

    return courses

def verifier_leakage(dossier):
    print("=" * 70)
    print("🔍 VÉRIFICATION DATA LEAKAGE")
    print("=" * 70)

    fichiers = [f for f in os.listdir(dossier) if f.endswith('.json')]

    # Cas suspects
    suspects_musique = 0  # Musique inclut la course du jour
    suspects_gains = 0    # Gains mis à jour post-course
    total = 0

    exemples_suspects = []

    for fichier in fichiers[:200]:  # Vérifie 200 fichiers
        chemin = os.path.join(dossier, fichier)
        try:
            with open(chemin, 'r', encoding='utf-8') as f:
                data = json.load(f)

            partants = data.get('partants', [])
            resultats = data.get('resultats', {})

            # Arrivée
            arrives = resultats.get('arrivee', [])
            if isinstance(arrives, str):
                arrives = [int(x.strip()) for x in arrives.split('-') if x.strip().isdigit()]

            # Place de chaque cheval
            place_map = {}
            for i, num in enumerate(arrives):
                if isinstance(num, int):
                    place_map[num] = i + 1

            for p in partants:
                total += 1
                num = p.get('numero', 0)
                musique_str = p.get('musique', '')
                gains = p.get('gains', 0) or 0

                # Vérifier la musique
                courses = parser_musique(musique_str)

                # Si le cheval a gagné (place 1) et sa musique commence par 1
                # C'est suspect : la musique inclurait la course du jour
                place_reelle = place_map.get(num, 99)

                if place_reelle == 1 and courses and courses[0] == 1:
                    suspects_musique += 1
                    if len(exemples_suspects) < 5:
                        exemples_suspects.append({
                            'fichier': fichier,
                            'cheval': p.get('nom', ''),
                            'musique': musique_str,
                            'place': place_reelle,
                            'gains': gains,
                            'probleme': 'Musique commence par 1 (victoire) alors que c\'est la course actuelle'
                        })

                # Vérifier les gains
                # Si gains > 0 et le cheval est classé, c'est normal
                # Mais si gains semblent inclure la course actuelle...
                # (difficile à vérifier sans historique)

        except Exception as e:
            pass

    # AFFICHAGE
    print(f"\n📊 Analyse sur {total} chevaux (200 courses)")
    print(f"\n🎵 Musique suspecte (commence par victoire): {suspects_musique}")
    print(f"   Taux: {suspects_musique/total*100:.1f}%")

    if suspects_musique > 0:
        print(f"\n🔴 ATTENTION: La musique semble inclure la course du jour!")
        print(f"   C'est du DATA LEAKAGE pur.")
        print(f"\n📋 Exemples:")
        for ex in exemples_suspects:
            print(f"   Fichier: {ex['fichier']}")
            print(f"   Cheval: {ex['cheval']}")
            print(f"   Musique: {ex['musique']}")
            print(f"   Place réelle: {ex['place']}")
            print(f"   Problème: {ex['probleme']}")
            print()
    else:
        print(f"\n✅ Musique propre (ne semble pas inclure la course du jour)")

    # Vérification supplémentaire : la structure de la musique
    print("\n" + "=" * 70)
    print("📖 EXPLICATION DE LA MUSIQUE")
    print("=" * 70)
    print("""
La musique hippique se lit de GAUCHE à DROITE (du plus récent au plus ancien):

   "6d2a(25)7aDaDa"
    ↑↑↑↑↑↑↑↑↑↑↑↑
    │││││││││││└─ Course il y a 10 courses (place D = disqualifié)
    ││││││││││└── Course il y a 9 courses (place D = disqualifié)
    │││││││││└─── Course il y a 8 courses (place a = arrivée)
    ││││││││└──── Course il y a 7 courses (place D = disqualifié)
    │││││││└───── Course il y a 6 courses (place 7 = 7ème)
    ││││││└────── (25) = parenthèses = année ou info bonus
    │││││└─────── Course il y a 5 courses (place 2 = 2ème)
    ││││└──────── Course il y a 4 courses (place d = disqualifié)
    │││└───────── Course il y a 3 courses (place 6 = 6ème)
    ││└────────── Course il y a 2 courses
    │└─────────── Course il y a 1 course
    └──────────── Course la PLUS RÉCENTE (hors course du jour)

Si la musique commence par "1" ou "a" et que le cheval a gagné la course,
c'est que la musique INCLUT la course du jour → DATA LEAKAGE.
    """)

    return suspects_musique

if __name__ == "__main__":
    verifier_leakage(DOSSIER_COURSES)