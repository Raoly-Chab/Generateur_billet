import json
import locale
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import qrcode
import os

##-- Configuration locale pour afficher les dates en français --##

locale.setlocale(locale.LC_TIME, "fr_FR")

  


with open("stadiums.json", "r", encoding="utf-8") as f:
        stadiums = {stadium["id"]: stadium for stadium in json.load(f)}

 

with open("tickets.json", "r", encoding="utf-8") as f:
        tickets = json.load(f)



with open("events.json", "r", encoding="utf-8") as f:
        events = {event["id"]: event for event in json.load(f)}

   

##-- Préparation des polices --##

font = "fonts/Paris2024.ttf"

font_team = ImageFont.truetype(font, size=36)
font_text = ImageFont.truetype(font, size=22)



##-- Création du dossier des tickets si inexistant --##

os.makedirs("tickets", exist_ok=True)

##-- Fonction pour afficher les informations d'un billet --##

def afficher_billets():
    print("Liste des billets disponibles :")
    for ticket in tickets:
        event = events[ticket["event_id"]]
        stadium = stadiums[event["stadium_id"]]
        date_event = datetime.fromisoformat(event["start"])
        date_str = date_event.strftime("%d/%m/%Y")
        time_str = date_event.strftime("%H:%M")
        
        print(f"Billet ID: {ticket['id']}")
        print(f"  - Match: {event['team_home']} vs {event['team_away']}")
        print(f"  - Date: {date_str} à {time_str}")
        print(f"  - Stade: {stadium['name']} - {stadium['location']}")
        print(f"  - Catégorie: {ticket['category']}")
        print(f"  - Prix: {ticket['price']} {'€' if ticket['currency'] == 'EUR' else '$'}")
        print("-" * 60) 

##-- Fonction pour imprimer des billets sélectionnés par l'utilisateur --##

def imprimer_billets():
    try:
        nombre_billets = int(input("Combien de billets voulez-vous imprimer ? "))
        if nombre_billets <= 0:
            print("Le nombre de billets doit être supérieur à 0.")
            return
    except ValueError:
        print("Erreur : Veuillez entrer un nombre valide.")
        return

  
    afficher_billets()

    billets_imprimer = []
    for i in range(nombre_billets):
        while True:
            try:
                ticket_id = input(f"Entrez l'ID du billet {i + 1} que vous souhaitez imprimer : ")
                ticket_trouve = None
                for ticket in tickets:
                    if ticket["id"] == ticket_id: 
                        ticket_trouve = ticket
                        break
                
                if ticket_trouve:
                    billets_imprimer.append(ticket_trouve)
                    break
                else:
                    print(f"Erreur : Le billet avec l'ID {ticket_id} n'existe pas. Essayez encore.")
            except ValueError:
                print("Erreur : Veuillez entrer un ID valide pour le billet.")
    
    ##-- Traitement des billets sélectionnés par l'utilisateur --##
    for ticket in billets_imprimer:
        event = events[ticket["event_id"]]
        stadium = stadiums[event["stadium_id"]]
        

        date_event = datetime.fromisoformat(event["start"])
        date_str = date_event.strftime("%d/%m/%Y")
        time_str = date_event.strftime("%H:%M")
        team_home = event["team_home"]
        team_away = event["team_away"]
        stadium_info = f"{stadium['name']} - {stadium['location']}"
        category = ticket["category"]
        seat = ticket["seat"] if ticket["seat"] != "free" else "Libre"
        price = f"{ticket['price']} {'€' if ticket['currency'] == 'EUR' else '$'}"
        
        ##-- Ouverture de l'image --##
        with Image.open("ticketJO.png") as im:
            draw = ImageDraw.Draw(im)
    
            draw.text((37, 426), team_home, font=font_team, fill=(51, 19, 104))
            draw.text((112, 503), team_away, font=font_team, fill=(51, 19, 104))
            draw.text((60, 588), stadium_info, font=font_text, fill="white")
            draw.text((60, 656), f"{date_str} à {time_str}", font=font_text, fill="white")
            draw.text((20, 756), category, font=font_text, fill="white")
            draw.text((200, 756), seat, font=font_text, fill="white")
            draw.text((325, 756), price, font=font_text, fill="white")

            ##-- Génération du QR Code --##

            qr = qrcode.QRCode(box_size=4)
            qr.add_data(ticket["id"])
            qr.make()
            qr_img = qr.make_image(fill='black', back_color='white')
            
            qr_img = qr_img.convert("RGB")
            qr_width, qr_height = qr_img.size
            box = (111, 340, 111 + qr_width, 340 + qr_height)
            im.paste(qr_img, box)

            # Sauvegarde du billet

            save_ticket = f"tickets/ticket_{ticket['id']}.png"
            im.save(save_ticket)
            print(f"Le billet {ticket['id']} a été généré et sauvegardé dans {save_ticket}")


def afficher_menu():
    print("\n--- Menu ---")
    print("1. Imprimer des billets")
    print("2. Quitter")
    choix = input("Que souhaitez-vous faire ? (1/2) : ")
    
    if choix == "1":
        imprimer_billets()
    elif choix == "2":
        print("Au revoir !")
        exit(0)
    else:
        print("Choix invalide, veuillez essayer de nouveau.")
        afficher_menu()

if __name__ == "__main__":
    while True:
        afficher_menu()
