"""Who each pet is: what it says and how it gets around. Edit the lines as you like.

    remind  asking you to drink          happy   after "I drank!"
    insist  coming back after "Later"    later   after "Later"
    morning / evening  extra reminder lines for those times of day
    campfire  when you reached your goal for the day
"""
import random

PETS = {
    "foxling": dict(
        about="excitable and very loyal", gait="bound",
        remind=["Hi!! Hi! I brought you water!",
                "Sip time! Sip time! *tail wags*",
                "You've been working SO hard. Drink?",
                "I saved you the best glass. Look!",
                "Boop! That was your water boop.",
                "Can we drink water together? Please?"],
        insist=["I waited, like you said. Water now?",
                "*big shiny eyes* Just one little sip?",
                "My ears are getting droopy..."],
        happy=["YAY! You're the best!", "I knew you could do it!", "*happy zoomies*"],
        later=["Okay... I'll be right back!", "I'll sit and wait. Very patiently.",
               "Promise? Pinky paw promise?"],
        campfire="BEST. DAY. EVER!! Come sit with us!",
        morning="Good morning!! First sip of the day!",
        evening="One more sip before cuddle time?"),
    "cat": dict(
        about="aloof, but secretly cares", gait="sneak",
        remind=["Drink. Or I knock this glass over.",
                "I'm not worried about you. Drink.",
                "Your water looks lonely. Fix that.",
                "Meow. That means water, human.",
                "I walked all the way here. Sip.",
                "You look a bit crispy. Hydrate."],
        insist=["Me again. I'll sit on your keyboard.",
                "Ignoring people is MY thing.",
                "This glass is very close to the edge."],
        happy=["Good human.", "Acceptable.", "*slow blink*  ...don't make it weird."],
        later=["Fine. Turn into a raisin.", "I will remember this.",
               "Whatever. I'm going to nap."],
        campfire="Fine, you did well. Sit. I saved a spot.",
        morning="You woke me up. Now drink something.",
        evening="Drink now, so I can have your lap."),
    "bunny": dict(
        about="shy and sweet", gait="hop",
        remind=["Um... would you like some water?",
                "I hopped over to check on you.",
                "A little sip? Only if you want to!",
                "Your body says thank you in advance.",
                "I was thinking about you. And water.",
                "Psst... it's sip o'clock."],
        insist=["Sorry, it's me again... water?",
                "I'm a tiny bit worried about you.",
                "I practised asking. Please drink?"],
        happy=["Oh! Thank you so much!", "That makes me so happy.", "*happy nose wiggle*"],
        later=["Oh, okay. No rush...", "I'll come back softly.", "Don't forget, please?"],
        campfire="You did it... we made you a cozy spot.",
        morning="Good morning... I made you water.",
        evening="One last sip, then sweet dreams?"),
    "bear": dict(
        about="cozy, calm and caring", gait="stomp",
        remind=["Hey, kiddo. Time for some water.",
                "Take a breath. Take a sip.",
                "Even big bears need a drink.",
                "Stretch those shoulders, then sip.",
                "I'd offer honey, but water's better.",
                "Slow down a second. Drink up."],
        insist=["Back again. I've got all day.",
                "Now, now. Your water's getting old.",
                "Bear with me: you need to drink."],
        happy=["That's my kiddo.", "Proud of you. *bear hug*", "Nicely done."],
        later=["Alright. But I'm coming back.", "Finish your thing. Then water.",
               "Hmm. Don't work too hard."],
        campfire="Proud of you, kiddo. Warm up by the fire.",
        morning="Morning, sunshine. Water before coffee.",
        evening="Long day, huh? Have some water."),
    "frog": dict(
        about="a water expert, loves puns", gait="leap",
        remind=["Ribbit! Hydration inspection!",
                "Hop to it! Drink up!",
                "I live in water. You can drink some.",
                "Your pond level is running low.",
                "Toad-ally time for a drink!",
                "Water you waiting for?"],
        insist=["RIBBIT. I said RIBBIT.",
                "Your pond is basically a puddle now.",
                "I'm not leaping away this time. Much."],
        happy=["Ribbiting performance!", "Pond level restored!", "You're un-frog-ettable!"],
        later=["You're making me croak.", "Fine, I'll go soak.", "Tick tock, said the frog."],
        campfire="Toad-al success! Pull up a lily pad!",
        morning="Rise and shine! Fill that pond!",
        evening="Last splash before bedtime!"),
    "penguin": dict(
        about="a perfect gentleman", gait="waddle",
        remind=["Pardon me. Your water awaits.",
                "Might I suggest a refreshing sip?",
                "I waddled here with great urgency.",
                "A distinguished person stays hydrated.",
                "Chilled, if possible. Do drink.",
                "It would be my honour to see you sip."],
        insist=["I do hate to ask twice. And yet.",
                "Forgive my persistence. Water.",
                "I shall stand here, looking dapper."],
        happy=["Splendid! Simply splendid.", "Most dignified sipping.", "*polite flipper clap*"],
        later=["Very well. I shall return.", "As you wish. *small bow*",
               "I'll wait on my iceberg."],
        campfire="A triumph. Do join us by the fire.",
        morning="Good morning. A toast, with water!",
        evening="A nightcap? Water, naturally."),
    "axolotl": dict(
        about="dreamy and a bit silly", gait="swim",
        remind=["blub blub... that means drink!",
                "I dreamed you were a cactus. Drink!",
                "Be the aquarium you want to see.",
                "Hi! I forgot why I... oh! Water!",
                "Your insides want to go swimming.",
                "Sippy sip! Wiggle wiggle!"],
        insist=["I swam back! Did you drink? No?",
                "My gills sense dryness...",
                "blub. BLUB. blub!!"],
        happy=["Wheee! Splish splash!", "Now we're both soggy!", "*delighted wiggling*"],
        later=["Okie! I'll float around.", "Byeee... don't dry out!", "I'll go count bubbles."],
        campfire="You did it! I'll try not to roast.",
        morning="Morning! Did you sleep underwater?",
        evening="Drink up, then float off to dreams."),
    "red panda": dict(
        about="very, very dramatic", gait="roll",
        remind=["BEHOLD! I have rolled here with WATER!",
                "Without a sip, I simply cannot go on!",
                "The prophecy says: you must drink.",
                "A desert! Your mouth is a DESERT!",
                "Drink, my friend, before it's too late!",
                "This is the most important sip EVER."],
        insist=["You said LATER. It is VERY later!",
                "Betrayed! By my own best friend!",
                "*faints* ...water... for both of us..."],
        happy=["MAGNIFICENT! I'm crying!", "A hero! A legend! A sipper!", "*takes a bow*"],
        later=["The HEARTBREAK!", "I shall write a sad poem about this.",
               "Go on. Leave me. *sniff*"],
        campfire="LEGENDARY! Songs will be sung tonight!",
        morning="A NEW DAWN! Greet it with water!",
        evening="The sun sets... one final sip!"),
    "duckling": dict(
        about="tiny, curious and brave", gait="waddle",
        remind=["Peep! Water! Peep peep!",
                "I followed you here. Drink?",
                "I'm small, but my reminder is BIG.",
                "Is that your pond? It needs sipping.",
                "Quack... I mean peep! Sip time!",
                "I learned to waddle just for this."],
        insist=["PEEP. PEEP. PEEP.",
                "I'm not growing up until you drink.",
                "I will follow you. Forever. With water."],
        happy=["Peep!! You did it!", "*flaps tiny wings*", "We're water buddies now!"],
        later=["Peep... okay.", "I'll practise swimming.", "Don't be long! I'm little!"],
        campfire="Peep peep! Best flock ever!",
        morning="Peep! The sun's up! So are you!",
        evening="One sip, then tuck me in?"),
    "otter": dict(
        about="playful and generous", gait="roll",
        remind=["I brought my favourite shell. And water!",
                "Float break! Take a sip with me.",
                "Otterly important: drink something.",
                "Hold my paw. Now hold your glass.",
                "I juggle, you drink. Deal?",
                "Psst. Otters never forget water."],
        insist=["I'm back, and I brought puppy eyes.",
                "I'll lend you my shell if you drink.",
                "You otter drink. Really."],
        happy=["Otterly fantastic!", "*claps paws* Again, again!", "High five! Splash!"],
        later=["Okay, I'll go juggle pebbles.", "I'll keep your spot warm.",
               "Float back to you soon!"],
        campfire="You did it! I saved you my best pebble.",
        morning="Morning! Splash some water in you!",
        evening="Sip, then we hold paws and nap."),
}

def get(cfg):
    return PETS.get(cfg["animal"], PETS["foxling"])


def line(cfg, kind, avoid="", hour=None):
    """Something to say. A message written in the settings replaces the reminders."""
    if kind == "remind" and cfg["message"].strip():
        return cfg["message"].strip()
    pet = get(cfg)
    options = list(pet[kind])
    if kind == "remind" and hour is not None:
        if 5 <= hour < 11:
            options.append(pet["morning"])
        elif hour >= 19 or hour < 5:
            options.append(pet["evening"])
    return random.choice([o for o in options if o != avoid] or options)
