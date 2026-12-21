"""CELS-019 proposed session checks. Each pair shares a unit objective."""
BANK = {
    "lit-01": [
        ("In “Pia mends socks”, which word shows the action?", "mends|Pia|socks", 0, "Mends tells us what Pia does."),
        ("In “Ben carries books”, which word shows the action?", "books|Ben|carries", 2, "Carries describes the action.")],
    "lit-02": [
        ("Eva leads Max. Which description agrees?", "Max leads Eva.|Max follows Eva.|Eva follows Max.", 1, "The leader is Eva, so Max follows."),
        ("Kai lends a pen to Lou. What happens?", "Lou borrows a pen from Kai.|Kai borrows from Lou.|Lou sells a pen.", 0, "Lou receives the loan from Kai.")],
    "lit-03": [
        ("How does “Ida calls Ron” change if Ron calls Ida instead?", "The time changes.|The caller and recipient swap.|Nothing changes.", 1, "Ron becomes the caller and Ida receives the call."),
        ("Compare “Rae pays Sal” with “Sal pays Rae”. What changes?", "The sum paid|The payment date|Who receives the money", 2, "Sal receives money first and Rae receives it in the second sentence.")],
    "lit-04": [
        ("Tell Bo to email Kit after lunch.", "Bo, email Kit after lunch.|Kit, email Bo after lunch.|Bo, email Kit before lunch.", 0, "Bo acts, Kit receives the email and lunch comes first."),
        ("Tell Jan to meet Mel outside at six.", "Mel, meet Jan inside at six.|Jan, meet Mel outside at six.|Jan, meet Mel outside at seven.", 1, "Only the second instruction keeps the person, place and time.")],
    "lit-05": [
        ("“Lea met Amy as she left.” What is unclear?", "Who met Amy|Whether they met|Who left", 2, "She could refer to either person."),
        ("“Al told Ed his bike was ready.” What needs clarification?", "Who owns the bike|What was ready|Who spoke", 0, "His could refer to Al or Ed.")],
    "lit-06": [
        ("Entry costs £5. Under-12s enter free. Which summary fits?", "Everyone pays £5.|Under-12s enter free and everyone else pays £5.|Everyone aged 12 or younger enters free.", 1, "Someone aged exactly 12 pays £5."),
        ("Buses run hourly. On Sundays they run every two hours instead. Which summary fits?", "Hourly every day|Every two hours daily|Hourly except every two hours on Sundays", 2, "Sunday replaces the ordinary hourly service.")],
    "num-01": [
        ("Two shelves hold 4 and 7 books. Which calculation totals them?", "7 minus 4|4 plus 7|4 times 7", 1, "Combining the shelves means adding 4 and 7."),
        ("Two bags hold 6 and 2 apples. How do you count all the apples?", "6 plus 2|6 minus 2|6 divided by 2", 0, "Both groups contribute to the total.")],
    "num-02": [
        ("Make ten first to add 7 and 5. What do you add to 7?", "2 then 3|3 then 5|3 then 2", 2, "7 plus 3 makes 10 and 2 remain."),
        ("Make ten first to add 9 and 6. What do you add to 9?", "1 then 5|1 then 6|5 then 1", 0, "Take 1 from 6 to reach 10, leaving 5.")],
    "num-03": [
        ("A reading rises from 32 to 41. Which sum checks the rise?", "32 + 8 = 40|32 + 9 = 41|41 + 9 = 50", 1, "The initial reading plus the rise must equal 41."),
        ("A score rises from 47 to 60. Which sum confirms the change?", "60 + 13 = 73|47 + 12 = 59|47 + 13 = 60", 2, "Adding 13 to the starting score gives the final score.")],
    "num-04": [
        ("Two equal fares plus a £3 fee total £17. Find one fare.", "£7|£8|£10", 0, "Subtract £3 and halve £14."),
        ("Five identical pens plus £1 delivery cost £16. Find one pen’s price.", "£2|£3|£4", 1, "Divide £15 by five.")],
    "num-05": [
        ("Four meals and one £6 fee cost £30. Why is (30 ÷ 4) − 6 wrong?", "It ignores the meals.|It adds the fee.|It deducts the full fee per meal.", 2, "Remove the fee once before dividing £24 by four."),
        ("A £4 fee plus £2 per visit totals £18. Why is 18 ÷ 2 too high?", "It counts the fee as visits.|It subtracts the fee twice.|It ignores the visit price.", 0, "Only £14 pays for visits, giving seven visits.")],
    "num-06": [
        ("A costs £9 plus £1 per trip. B costs £4 per trip. When are costs equal and which is cheaper at four trips?", "Two trips, A|Three trips, A|Three trips, B", 1, "Both cost £12 at three. At four A costs £13 and B costs £16."),
        ("A costs £10 plus £2 per call. B costs £4 per call. When are costs equal and which is cheaper at three calls?", "Five calls, A|Four calls, B|Five calls, B", 2, "Both cost £20 at five. At three B costs £12 and A costs £16.")],
    "rea-01": [
        ("Every finalist gets a medal. Ali is a finalist. What follows?", "Ali wins gold.|Ali gets a medal.|Ali came first.", 1, "The rule guarantees a medal only."),
        ("Every blue box is sealed. Box X is blue. What follows?", "X is sealed.|X is empty.|X is heavy.", 0, "The rule applies to every blue box including X.")],
    "rea-02": [
        ("Every runner gets a number. Number holders may start. Bea runs in this race. Which chain applies?", "Start implies runner.|Number implies runner.|Runner implies number, then permission to start.", 2, "Apply the runner rule before the number rule."),
        ("All guides get keys. Key holders may enter. Sol is a guide. Which chain applies?", "Guide to key to permission|Permission to key to guide|Key to guide to permission", 0, "Being a guide gives Sol a key and therefore permission.")],
    "rea-03": [
        ("All pears here are green. A fruit here is green. Must it be a pear?", "Yes, by colour.|No, other fruit could be green.|It cannot be a pear.", 1, "The rule does not exclude green apples."),
        ("All coaches wear hats. Jay wears a hat. What can we infer?", "Jay coaches.|Jay cannot coach.|Jay might coach or might not.", 2, "The rule allows other people to wear hats too.")],
    "rea-04": [
        ("Only signed forms received before noon qualify. All such forms qualify. Which qualifies?", "Signed at 11 and received at noon|Unsigned and received at 10|Signed and received at 11 am", 2, "Both signature and receipt before noon are required."),
        ("A code works exactly when it is active and has four digits. Which works?", "Active 1234|Inactive 1234|Active 123", 0, "Only the active four-digit code meets both tests.")],
    "rea-05": [
        ("Which case disproves “All open shops are busy”?", "A busy open shop|A quiet open shop with no customers or work underway|A closed shop", 1, "An open shop with nothing happening breaks the claim."),
        ("Which observation disproves “Every square tile is blue”?", "A blue circle|A blue square|A red square tile with no blue", 2, "The tile meets the shape condition but fails the colour claim.")],
    "rea-06": [
        ("All members except juniors may vote. Voters need ID. A member has ID. Is permission certain?", "No, the member could be junior.|Yes, ID guarantees it.|No member can vote.", 0, "ID alone does not rule out the junior exception."),
        ("All staff except interns may park. Everyone who parks needs a permit. Ren is staff with a permit. What is missing?", "Ren’s car colour|Whether Ren is an intern|Whether Ren has a permit", 1, "A permit does not remove the intern exception.")],
}


def attach(units, bank=BANK):
    if set(bank) != {u["id"] for u in units}:
        raise ValueError("Incomplete reassessment bank")
    seen = {u["question"] for u in units}
    result = []
    for u in units:
        variants = []
        for question, options, answer, why in bank[u["id"]]:
            choices = options.split("|")
            if (not question.strip() or question in seen or not why.strip()
                    or type(answer) is not int or answer not in range(3)
                    or len(choices) != 3 or not all(c.strip() for c in choices)
                    or len({c.strip().casefold() for c in choices}) != 3):
                raise ValueError("Invalid reassessment")
            seen.add(question)
            variants.append(dict(question=question, choices=choices, answer=answer, why=why))
        if len(variants) != 2:
            raise ValueError("Expected two alternatives")
        result.append(dict(u, variants=variants))
    return result
