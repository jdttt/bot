# bot.py
import datetime
import random,mechanicalsoup,string,sqlite3,datetime
from discord.ext import commands
from modz.emoji import discord_emojis
from modz.nameconvert import nameconvert
from modz.numToRating import numToRating
from modz.help import help
from modz.ratingSystem import rateModeStart,rateModeContinue,RateMode,rateFilm
from modz.pickSystem import pick,undopick,addimdb
from modz.displayStats import displayStats, lastFive, leaderboard
from modz.botsay import botsay, Botsay
from modz.memberSeenAndPick import memberSeen
from modz.sqliteHelpers import getMembers,getIMDbForFilmLIKE,getOrCreateAndGetUserID,insert,select,getUserID,delete,today
from modz.buttonTest import buttonTest
from modz.sqliteHelpers import getAllPicks,FDCon,MDCon
from modz.langDict import langDict
import os
import discord
from dotenv import load_dotenv


members = getMembers()

attendees = members

botsayer = Botsay()

def log(user: str,function: str):
    with open("log.txt","a") as logfile:
        logfile.write(f"{datetime.datetime.now()}: {user} used {function}\n")

def tryprint(str):
    try: 
        print(str)
    except:
        doNothin()
    return

ratemode = RateMode()

# imdbdb = []
# readIMDb(imdbdb)

def doNothin():
    return

load_dotenv()

sites = { 'rottentomatoes': 'rottentomatoes.com', 
         'wikipedia': 'wikipedia.org', 
         'google (feeling lucky)': '',
         'justwatch': 'justwatch.com' }

genres = [
"Any Genre",
"Comedy",
"Fantasy",
"Drama",
"Family",
"Documentary",
"Music",
"Thriller",
"Crime",
"Action",
"Adventure",
"Biography",
"Romance",
"News",
"Sport",
"Animation",
"War",
"History",
"Mystery",
"Sci-Fi",
"Horror",
"Musical",
"Western",
"Film-Noir",
"Game-Show",
]

ratings = [
    discord.app_commands.Choice(name="A+", value = 13),
    discord.app_commands.Choice(name="A",  value = 12),
    discord.app_commands.Choice(name="A-", value = 11),
    discord.app_commands.Choice(name="B+", value = 10),
    discord.app_commands.Choice(name="B",  value = 9),
    discord.app_commands.Choice(name="B-", value = 8),
    discord.app_commands.Choice(name="C+", value = 7),
    discord.app_commands.Choice(name="C",  value = 6),
    discord.app_commands.Choice(name="C-", value = 5),
    discord.app_commands.Choice(name="D+", value = 4),
    discord.app_commands.Choice(name="D",  value = 3),
    discord.app_commands.Choice(name="D-", value = 2),
    discord.app_commands.Choice(name="F",  value = 1),
    discord.app_commands.Choice(name="No Rating",  value = 0),
    discord.app_commands.Choice(name="Unseen",  value = -1),
]

memberchoice = [discord.app_commands.Choice(name=member, value=member) for member in members]

TOKEN = os.getenv('DISCORD_TOKEN')

bot = commands.Bot(command_prefix='!', intents=discord.Intents.all())
guild = discord.Object(id=848303003199209532)

async def random_quick_response(interaction: discord.Interaction):
    await interaction.response.send_message(f"{random.choice(["titty titty", "mcgurgen", "my wife!", "i miss the bk broiler", "is this a fat?", "i honked on it", "it's a... touch it", "my wife got all weird", "is stankin: is you", "i don't have a donger", "my weasel ran me"]).capitalize()} {random.choice(discord_emojis)}")
    return

async def films_autocomplete(interaction: discord.Interaction, current: str,) -> list[discord.app_commands.Choice[str]]:
    con = FDCon()
    films = []
    user_id: int = -1
    try:
        user_id = select(con.cur(),"id",tables=["Members"], name=nameconvert(interaction.user.name))[0][0]
    except Exception as e:
        print(f"Error getting user_id: {e}")
        return []
    try:
        films = [tup[0] for tup in select(con.cur(),"film_name",tables=["Lists"],user_id=user_id)]
        films += [tup[0] for tup in select(con.cur(),"film_name",tables=["Films","Pickers"],joins=[r"Films.id=Pickers.film_id"])]
    except Exception as e:
        print(f"Error getting films: {e.with_traceback}")
        return []
    ret = [discord.app_commands.Choice(name=film, value=film) for film in films if current.lower() in film.lower()]
    random.shuffle(ret)
    return ret[:25]

async def picks_autocomplete(interaction: discord.Interaction, current: str,) -> list[discord.app_commands.Choice[str]]:
    films = getAllPicks()
    ret = [discord.app_commands.Choice(name=string.capwords(film), value=film) for film in films if current.lower() in film]
    ret.reverse()
    return ret[:25]

async def seen_picks_autocomplete(interaction: discord.Interaction, current: str,) -> list[discord.app_commands.Choice[str]]:
    films = getAllPicks()
    films.append("all")
    ret = [discord.app_commands.Choice(name=string.capwords(film), value=film) for film in films if current.lower() in film]
    ret.reverse()
    return ret[:25]

async def genre_autocomplete(interaction: discord.Interaction, current: str,) -> list[discord.app_commands.Choice[str]]:
    ret = [discord.app_commands.Choice(name=genre, value=genre) for genre in genres if current.lower() in genre.lower()]
    random.shuffle(ret)
    if discord.app_commands.Choice(name="Any Genre", value="Any Genre") in ret:
        dummy = ret[0]
        repind = ret.index(discord.app_commands.Choice(name="Any Genre", value="Any Genre"))
        ret[0] = ret[repind]
        ret[repind] = dummy
    return ret[:25]

async def lang_autocomplete(interaction: discord.Interaction, current: str,) -> list[discord.app_commands.Choice[str]]:
    ret = [discord.app_commands.Choice(name=string.capwords(langDict[key]), value=key) for key in langDict.keys() if current.lower() in langDict[key].lower()]
    random.shuffle(ret)
    if discord.app_commands.Choice(name="Any Language", value="any") in ret:
        dummy = ret[0]
        repind = ret.index(discord.app_commands.Choice(name="Any Language", value="any"))
        ret[0] = ret[repind]
        ret[repind] = dummy
    return ret[:25]

async def list_autocomplete(interaction: discord.Interaction, current: str,) -> list[discord.app_commands.Choice[str]]:
    con = FDCon()
    films = []
    user_id: int = -1
    try:
        user_id = select(con.cur(),"id",tables=["Members"], name=nameconvert(interaction.user.name))[0][0]
    except Exception as e:
        print(f"Error getting user_id: {e}")
        return []
    try:
        films = [tup[0] for tup in select(con.cur(),"film_name",tables=["Lists"],user_id=user_id)]
    except Exception as e:
        print(f"Error getting films: {e.with_traceback}")
        return []
    ret = [discord.app_commands.Choice(name=film, value=film) for film in films if current.lower() in film.lower()]
    random.shuffle(ret)
    return ret[:25]

@bot.tree.command(name="listadd", description="add a film to your list", guild=guild)
async def add_to_list(interaction: discord.Interaction, film: str):
    film_sanitized = film.lower().strip().strip('\n')
    username = nameconvert(interaction.user.name)
    try:
        user_id = getOrCreateAndGetUserID(username)
        con = sqlite3.connect("filmdata.db")
        cur = con.cursor()
        insert(cur, "Lists", user_id=user_id, film_name=film_sanitized)
        con.commit()
        con.close()
    except Exception as e:
        await interaction.response.send_message(f"Error: {e}", ephemeral=True)
        return
    await interaction.response.send_message(f"Added: {string.capwords(film_sanitized)}", ephemeral=True)
    log(username,"listadd")

@bot.tree.command(name="listcut", description="cut a film from your list", guild=guild)
@discord.app_commands.autocomplete(film=list_autocomplete)
async def cut_from_list(interaction: discord.Interaction, film: str):
    try:
        con = FDCon()
        if len(select(con.cur(),r"*",tables=["Lists, Members"],joins=["Lists.user_id=Members.id"],Members__name=nameconvert(interaction.user.name),film_name=film)) < 1:
            raise Exception(f"{film} is not in your list")
        user_id = select(con.cur(),"id",tables=["Members"],name=nameconvert(interaction.user.name))[0][0]
        delete(con.cur(),"Lists",user_id=user_id,film_name=film)
        con.commit()
    except Exception as e:
        await interaction.response.send_message(f"Error: {e}", ephemeral=True)
        return
    await interaction.response.send_message(f"Cut: {string.capwords(film)}", ephemeral=True)

@bot.tree.command(name="list", description="display and search your list", guild=guild)
@discord.app_commands.autocomplete(film=list_autocomplete)
async def display_from_list(interaction: discord.Interaction, film: str):
    try:
        con = FDCon()
        film_tup_list = select(con.cur(),r"Lists.film_name",tables=["Lists, Members"],joins=["Lists.user_id=Members.id"],Members__name=nameconvert(interaction.user.name),film_name=film) 
        if len(film_tup_list) < 1:
            raise Exception(f"{film} is not in your list")
        else:
            film = film_tup_list[0][0]
        imdb_raw_list = select(con.cur(),"imdb_id", tables=["IMDb_ids","Films"], joins=["IMDb_ids.film_id=Films.id"], film_name=film)
        if len(imdb_raw_list) > 0:
            await interaction.response.send_message(f'[{string.capwords(film)}](http://www.imdb.com/title/{imdb_raw_list[0][0]})',ephemeral=True)
            return
        br = mechanicalsoup.StatefulBrowser()
        br.open("http://google.com")
        form = br.select_form()
        form["q"] = f"{film} site:imdb.com"
        form.choose_submit("btnI")
        result = br.submit_selected()
        await interaction.response.send_message(f'[{string.capwords(film)}]({result.url})', ephemeral=True)
        log(interaction.user.name,"list")
    except Exception as e:
        await interaction.response.send_message(f"Error: {e}", ephemeral=True)

@bot.tree.command(name="imdb", description="get imdb link to *any* film", guild=guild)
@discord.app_commands.autocomplete(film=films_autocomplete)
async def list_films(interaction: discord.Interaction, film: str):
    try:
        con = FDCon()
        imdb_raw_list = select(con.cur(),"imdb_id", tables=["IMDb_ids","Films"], joins=["IMDb_ids.film_id=Films.id"], film_name=film)
        if len(imdb_raw_list) > 0:
            await interaction.response.send_message(f'[{string.capwords(film)}](http://www.imdb.com/title/{imdb_raw_list[0][0]})',ephemeral=True)
            return
        br = mechanicalsoup.StatefulBrowser()
        br.open("http://google.com")
        form = br.select_form()
        form["q"] = f"{film} site:imdb.com"
        form.choose_submit("btnI")
        result = br.submit_selected()
        await interaction.response.send_message(f'[{string.capwords(film)}]({result.url})',ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"Error: {e}")
        raise e


@bot.tree.command(name="crowdpleaser", description="grab a selection of crowdpleaser films", guild=guild)
@discord.app_commands.choices(visibility=[discord.app_commands.Choice(name="Private",  value = 0), discord.app_commands.Choice(name="Public", value = 1)])
@discord.app_commands.choices(era=
                  [discord.app_commands.Choice(name="Doesn't Matter",  value = "1890:"+str(datetime.datetime.now().year)),
                   discord.app_commands.Choice(name="Golden Age",  value = "1890:1945"),
                   discord.app_commands.Choice(name="Postwar", value = "1946:1959"),
                   discord.app_commands.Choice(name="The Sixties", value = "1960:1969"),
                   discord.app_commands.Choice(name="The Seventies", value = "1970:1979"),
                   discord.app_commands.Choice(name="The Eighties", value = "1980:1989"),
                   discord.app_commands.Choice(name="The Nineties", value = "1990:1999"),
                   discord.app_commands.Choice(name="The Oughts", value = "2000:2009"),
                   discord.app_commands.Choice(name="The Teens", value = "2010:2019"),
                   discord.app_commands.Choice(name="The Twenties", value = "2020:"+str(datetime.datetime.now().year)),
                   ])
async def crowdpleaser(interaction: discord.Interaction, visibility: int, era: str):
    try:
        con = MDCon()
        channel = interaction.channel
        gen_films = []
        # await interaction.response.defer()
        gen_films = select(con.cur(),
                           "Films.title",
                           "Films.tconst",
                           tables=["Films","Ratings","Years"],
                           joins=["Ratings.tconst=Films.tconst",
                                  "Ratings.rating >= 7.3",
                                  "Ratings.numVotes > 70000",
                                  "Years.tconst=Films.tconst",
                                 f"Years.year >= {era.split(':')[0]}",
                                 f"Years.year <= {era.split(':')[1]}"],
                           qualifiers=["ORDER BY RANDOM() LIMIT 5"])
        res = f"{'\n'.join([f"[{x[0]}](http://www.imdb.com/title/{x[1]})" for x in set(gen_films)])}"
        res = res if len(res)>0 else "No results! :pregnant_man:"

        if not interaction.is_expired():
            await interaction.response.send_message(res,ephemeral=True if visibility == 0 else False)
        else:
            await botsayer.setChannel(channel).say(res)

        log(interaction.user.name, "crowdpleaser")

    except Exception as e:
        try:
            await interaction.response.send_message(f"Error: {e}")
        except Exception as e1:
            try:
                await botsayer.setChannel(interaction.channel).say(f"Error: {e1}")
            except Exception as e2:
                print(f"ERROR: {e2}")


@bot.tree.command(name="grab", description="grab a selection of random films meeting search criteria", guild=guild)
@discord.app_commands.autocomplete(genre=genre_autocomplete)
@discord.app_commands.autocomplete(language=lang_autocomplete)
@discord.app_commands.choices(visibility=[discord.app_commands.Choice(name="Private",  value = 0), discord.app_commands.Choice(name="Public", value = 1)])
async def grab(interaction: discord.Interaction,genre: str,language: str,visibility: int):
    try:
        con = MDCon()
        channel = interaction.channel
        cannes_films = []
        gen_films = []
        # await interaction.response.defer()
        cannes_limit = random.randint(1,4)
        gen_limit = 5 - cannes_limit


        # lang and genre specified <== 12/13/24 17:54:01 # 
        if not language.startswith("any") and not genre.lower().startswith("any"):
            cannes_or_criterion = select(con.cur(),
                                         "Films.title",
                                         "Films.tconst",
                                         tables=["Films","Genres","Languages","Ratings"],
                                         joins=["Ratings.tconst=Films.tconst",
                                                "Films.tconst=Genres.tconst",
                                                "Languages.tconst=Films.tconst",
                                                "Films.tconst IN (SELECT tconst FROM Cannes UNION SELECT tconst FROM Criterion)",
                                                "Ratings.rating > 6.5",
                                                "Ratings.numVotes > 3000"],
                                         qualifiers=[f"ORDER BY RANDOM() LIMIT {cannes_limit}"],
                                         Languages__lang=language,
                                         Genres__genre=genre)
            gen_films = select(con.cur(),
                               "Films.title",
                               "Films.tconst",
                               tables=["Films","Genres","Ratings","Languages"],
                               joins=["Ratings.tconst=Films.tconst",
                                      "Films.tconst=Genres.tconst",
                                      "Languages.tconst=Films.tconst",
                                      "Ratings.rating > 7",
                                      "Ratings.numVotes > 10000"],
                               qualifiers=[f"ORDER BY RANDOM() LIMIT {gen_limit}"],
                               Genres__genre=genre,
                               Languages__lang=language)

        # lang specified, any genre <== 12/13/24 17:54:14 # 
        elif not language.startswith("any") and genre.lower().startswith("any"):
            cannes_or_criterion = select(con.cur(),
                                         "Films.title",
                                         "Films.tconst",
                                         tables=["Films","Languages","Ratings"],
                                         joins=["Ratings.tconst=Films.tconst",
                                                "Languages.tconst=Films.tconst",
                                                "Films.tconst IN (SELECT tconst FROM Cannes UNION SELECT tconst FROM Criterion)",
                                                "Ratings.rating > 6.5",
                                                "Ratings.numVotes > 3000"],
                                         qualifiers=[f"ORDER BY RANDOM() LIMIT {cannes_limit}"],
                                         Languages__lang=language)
            gen_films = select(con.cur(),
                               "Films.title",
                               "Films.tconst",
                               tables=["Films","Ratings","Languages"],
                               joins=["Ratings.tconst=Films.tconst",
                                      "Languages.tconst=Films.tconst", 
                                      "Ratings.rating > 7",
                                      "Ratings.numVotes > 10000"],
                               qualifiers=[f"ORDER BY RANDOM() LIMIT {gen_limit}"],
                               Languages__lang=language)

        # any lang, any genre<== 12/13/24 17:54:25 # 
        elif language.startswith("any") and genre.lower().startswith("any"):
            cannes_or_criterion = select(con.cur(),
                                         "Films.title",
                                         "Films.tconst",
                                         tables=["Films","Ratings"],
                                         joins=["Ratings.tconst=Films.tconst",
                                                "Films.tconst IN (SELECT tconst FROM Cannes UNION SELECT tconst FROM Criterion)",
                                                "Ratings.rating > 6.5",
                                                "Ratings.numVotes > 3000"],
                                         qualifiers=[f"ORDER BY RANDOM() LIMIT {cannes_limit}"])
            gen_films = select(con.cur(),
                               "Films.title",
                               "Films.tconst",
                               tables=["Films","Ratings"],
                               joins=["Ratings.tconst=Films.tconst",
                                      "Ratings.rating > 7",
                                      "Ratings.numVotes > 10000"],
                               qualifiers=[f"ORDER BY RANDOM() LIMIT {gen_limit}"])

        # any lang, genre specified <== 12/13/24 17:54:53 # 
        else:
            cannes_or_criterion = select(con.cur(),
                                         "Films.title",
                                         "Films.tconst",
                                         tables=["Films","Ratings","Genres"],
                                         joins=["Ratings.tconst=Films.tconst",
                                                "Genres.tconst=Films.tconst",
                                                "Films.tconst IN (SELECT tconst FROM Cannes UNION SELECT tconst FROM Criterion)",
                                                "Ratings.rating > 6.5",
                                                "Ratings.numVotes > 3000"],
                                         qualifiers=[f"ORDER BY RANDOM() LIMIT {cannes_limit}"],
                                         Genres__genre=genre)
            gen_films = select(con.cur(),
                               "Films.title",
                               "Films.tconst",
                               tables=["Films","Genres","Ratings"],
                               joins=["Ratings.tconst=Films.tconst",
                                      "Films.tconst=Genres.tconst", 
                                      "Ratings.rating > 6.5",
                                      "Ratings.numVotes > 3000"],
                               qualifiers=[f"ORDER BY RANDOM() LIMIT {gen_limit}"],
                               Genres__genre=genre)

        res = f"{'\n'.join([f"[{x[0]}](http://www.imdb.com/title/{x[1]})" for x in set(cannes_or_criterion + gen_films)])}"
        res = res if len(res)>0 else "No results! :pregnant_man:"

        if not interaction.is_expired():
            await interaction.response.send_message(res,ephemeral=True if visibility == 0 else False)
        else:
            await botsayer.setChannel(channel).say(res)

        log(interaction.user.name, "grab")

    except Exception as e:
        try:
            await interaction.response.send_message(f"Error: {e}")
        except Exception as e1:
            try:
                await botsayer.setChannel(interaction.channel).say(f"Error: {e1}")
            except Exception as e2:
                print(f"ERROR: {e2}")

@bot.tree.command(name="rand", description="get an imdb link to a random film from your list", guild=guild)
@discord.app_commands.choices(visibility=[ discord.app_commands.Choice(name="Private",  value = 0), discord.app_commands.Choice(name="Public", value = 1) ])
async def rand(interaction: discord.Interaction,visibility: int):
    try:
        con = FDCon()
        user_id = select(con.cur(),"id",tables=["Members"],name=nameconvert(interaction.user.name))[0][0]
        random_film = [tup[0] for tup in select(con.cur(),"film_name",tables=["Lists"],qualifiers=["ORDER BY RANDOM() LIMIT 1"],user_id=user_id)][0]
        imdb_raw_list = select(con.cur(),"imdb_id", tables=["IMDb_ids","Films"], joins=["IMDb_ids.film_id=Films.id"], film_name=random_film)
        if len(imdb_raw_list) > 0:
            await interaction.response.send_message(f'[{string.capwords(random_film)}](http://www.imdb.com/title/{imdb_raw_list[0][0]})',ephemeral=True)
            return
        br = mechanicalsoup.StatefulBrowser()
        br.open("http://google.com")
        form = br.select_form()
        form["q"] = f"{random_film} site:imdb.com"
        form.choose_submit("btnI")
        result = br.submit_selected()
        await interaction.response.send_message(f'[{string.capwords(random_film)}]({result.url})', ephemeral=False if visibility == 1 else True)
        log(interaction.user.name, "rand")
    except Exception as e:
        await interaction.response.send_message(f"Error: {e}")

@bot.tree.command(name="goofy", description="use goofy capitalization", guild=guild)
async def goofy(interaction: discord.Interaction, message: str):
    message = message.lower()
    chars = list(message)
    for i, c in enumerate (chars):
        if random.choice([0,1]) == 1:
            chars[i] = str.upper(c)
    message = "".join(chars)
    await interaction.response.send_message(message)
    return

@bot.tree.command(name="realrate", description="use a real number between 5 and 10 to rate a film", guild=guild)
@discord.app_commands.autocomplete(film=picks_autocomplete)
async def realrate(interaction: discord.Interaction, film: str, rating: float):
    if not 5 <= rating <= 10:
        await interaction.response.send_message("Your rating must be a real number between 5 (F) and 10 (A+).")
        return

    # converting to the 13 scale
        # case 1:  return "F"
        # case 2:  return "D-"
        # case 3:  return "D"
        # case 4:  return "D+"
        # case 5:  return "C-"
        # case 6:  return "C"
        # case 7:  return "C+"
        # case 8:  return "B-"
        # case 9: return "B"
        # case 10: return "B+"
        # case 11: return "A-"
        # case 12: return "A"
        # case 13: return "A+"
    # 6 -> 2, 7 -> 5, 8 -> 8, 9 -> 11
    # 3x - 16
    def letterbase(num):
        num = num - (num%1)
        return (3*num) - 16

    rating_frac_part = rating%1
    if rating < 6:
        rating = (rating - 5)
    elif rating_frac_part < 0.3:
        rating = (rating_frac_part/0.3)+letterbase(rating)
    elif rating_frac_part == 0.3:
        rating = letterbase(rating)+1
    elif rating%1 < 0.7:
        rating = (((rating%1)-0.3)/0.4)+letterbase(rating)+1
    elif rating_frac_part == 0.7:
        rating = letterbase(rating)+2
    else:
        rating = (((rating%1)-0.7)/0.3)+letterbase(rating)+2

    print(f"converted rating: {rating}")

    try:
        response = await rateFilm(nameconvert(interaction.user.name),film,rating)
    except Exception as e:
        await interaction.response.send_message(f"Error: {e}", ephemeral=True)
        return
    await interaction.response.send_message(response)

from fractions import Fraction
def whole(num):
    return num - num%1
def deccy(num):
    return num%1
def nicenum(num):
    num = (num/12)*10
    if num%1 == 0:
        return f"{int(num)}"
    if num < 1:
        return f"{Fraction(deccy(num)).limit_denominator()}"
    if num > 1: 
        return f"{int(whole(num))} {Fraction(deccy(num)).limit_denominator()}"

def convert(num):
    if num < 2:
        num = num + 4
    elif num < 11:
        num = ((num - 2)/3)+6
    else:
        num = ((num - 11)/2)+9
    return num
@bot.tree.command(name="scale", description="find where a grade falls on the 10 point scale", guild=guild)
async def rate(interaction: discord.Interaction):
    await interaction.response.send_message('\n'.join([f"{numToRating(x+1)} starts at {convert(x+1)}." for x in range(0,13)]))

@bot.tree.command(name="rate", description="rate a film that was watched on a movie night", guild=guild)
@discord.app_commands.autocomplete(film=picks_autocomplete)
@discord.app_commands.choices(rating=ratings)
async def rate(interaction: discord.Interaction, film: str, rating: discord.app_commands.Choice[int]):
    try:
        response = await rateFilm(nameconvert(interaction.user.name),film,rating.value)
    except Exception as e:
        await interaction.response.send_message(f"Error: {e}", ephemeral=True)
        return
    await interaction.response.send_message(response)

@bot.tree.command(name="pick", description="declare your film pick", guild=guild)
async def pick_func(interaction: discord.Interaction, film: str):
    try:
        await pick(nameconvert(interaction.user.name),film,botsayer.setChannel(interaction.channel))
        await interaction.response.send_message(f"Here's how I felt about {string.capwords(film)}: {random.choice(discord_emojis)}")
    except Exception as e:
        await botsayer.setChannel(interaction.channel).say(f"Error: {e}")

@bot.tree.command(name="addimdb", description="adds a film to the imdb dataset (you probably don't want this)", guild=guild)
@discord.app_commands.autocomplete(film=films_autocomplete)
async def addimdb_func(interaction: discord.Interaction, film: str):
    await random_quick_response(interaction)
    try:
        await addimdb(film,botsayer.setChannel(interaction.channel))
    except Exception as e:
        await botsayer.setChannel(interaction.channel).say(f"Error: {e}")

@bot.tree.command(name="seen", description="print a summary of a club member's ratings", guild=guild)
@discord.app_commands.choices(member=[discord.app_commands.Choice(name=string.capwords(member), value=member) for member in members])
@discord.app_commands.autocomplete(film=seen_picks_autocomplete)
async def seen(interaction: discord.Interaction, member: str, film: str):
    await random_quick_response(interaction)
    await memberSeen(member, film, botsayer.setChannel(interaction.channel))


@bot.tree.command(name="choose", description="choose randomly between stuff separated by semicolons", guild=guild)
async def choose(interaction: discord.Interaction, choose_string: str):
    alternatives = [x for x in choose_string.strip().split(";") if x != ""]
    if len(alternatives) <= 1:
        await interaction.response.send_message("Error: The options must be separated by semicolons like a; b; c; d", ephemeral=True)
        return
    await interaction.response.send_message(f"From {', '.join(alternatives)}... I choose {alternatives[random.randint(0,len(alternatives)-1)].strip()}! :pregnant_man:")

@bot.tree.command(name="lastfive", description="print the last five picks", guild=guild)
async def lastfive(interaction: discord.Interaction):
    await interaction.response.send_message(lastFive())

@bot.tree.command(name="undopick", description="undo your picks from today", guild=guild)
async def undo_pick(interaction: discord.Interaction):
    response = ""
    try:
        response = await undopick(nameconvert(interaction.user.name),botsayer.setChannel(interaction.channel))
        await interaction.response.send_message(response)
    except Exception as e:
        await botsayer.say(f"Error: {e}")

@bot.tree.command(name="leaderboard", description="print a ranking of club films based on everyone's ratings", guild=guild)
async def leaderboard_command(interaction: discord.Interaction):
    await interaction.response.send_message(":clapper:")
    await leaderboard(botsayer.setChannel(interaction.channel))

@bot.tree.command(name="search", description="execute a websearch using one of various sites", guild=guild)
@discord.app_commands.choices(site=[discord.app_commands.Choice(name=key, value=sites[key]) for key in sites.keys()])
async def websearch(interaction: discord.Interaction, site: str, query: str):
    br = mechanicalsoup.StatefulBrowser()
    br.open("http://google.com")
    form = br.select_form()
    form["q"] = query+f" site:{site}" if site != "" else query
    try:
        form.choose_submit("btnI")
        result = br.submit_selected()
        await interaction.response.send_message(result.url)
    except Exception as e:
        await interaction.response.send_message(f"Error: {e}", ephemeral=True)

async def getAndPrintCommands():
    bot.tree.clear_commands(guild=None)
    bot.tree.remove_command("test", guild=None)
    bot.tree.remove_command("test", guild=None)
    done = await bot.tree.sync()
    print(done, "done")

@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync(guild=guild)
        print(f'{bot.user} has connected to Discord!')
        print(f'synced {len(synced)} commands')
    except Exception as e:
        print(f"error: {e}")



##########################
#  On_message Reactions  #
##########################


@bot.event
async def on_message(message: discord.Message):
    if message.author == bot.user:
        return # ignoring bots own messages
    guild = message.guild
    channel = message.channel
    mess: str = message.content.lower()
    await buttonTest(message)
    await help(message)

    # rating functions <== 11/16/24 15:27:34 # 
    # for member in members:
    #     if mess.startswith(f"{member}rate:"):
    #         await rateFilm(member,mess,botsayer.setChannel(channel),tryprint)
    if nameconvert(message.author.name) in ratemode.keys():
        await rateModeContinue(ratemode,nameconvert(message.author.name),mess,botsayer.setChannel(channel),tryprint)
    if mess.startswith("ratemode"):
        await rateModeStart(ratemode,False,nameconvert(message.author.name),botsayer.setChannel(channel),tryprint)
    if mess.startswith("rateunseen"):
        await rateModeStart(ratemode,True,nameconvert(message.author.name),botsayer.setChannel(channel),tryprint)

    # stat functions <== 11/16/24 15:28:07 # 
    await displayStats(mess, botsay, channel)

    if mess.startswith("getcommands"):
        await getAndPrintCommands()

    if mess.startswith("!"):
        await botsayer.setChannel(channel).say("Try using an initial / instead of ! if you're trying to execute a command. :pregnant_man:")
    
bot.run(TOKEN)
