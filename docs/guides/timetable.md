# A timetable

*Templates: [`guess one-to-one assignment`](../reference/closures.md#dumboguess-one-to-one-assignment),
[`all different per group`](../reference/sets-and-counting.md#dumboall-different-per-group),
[`minimize selected`](../reference/optimization.md#dumbominimize-selected). Program: [timetable.asp](timetable.asp).*

A small language school gives five lessons a week. Every lesson needs a room and a slot. A room hosts one lesson at a
time and must seat the whole class. A teacher gives one lesson at a time, and a class follows one lesson at a time. Carla
is away in slot 1. Slot 3 is in the evening: as few students as possible should have to come then.

## The steps

| the text | the step | with |
|---|---|---|
| every lesson needs a room and a slot; a room hosts one lesson at a time | give each lesson its own place | `guess one-to-one assignment` |
| the room seats the class; Carla is away | say which places a lesson can take | a rule |
| one lesson at a time for a teacher, and for a class | different slots in each group of lessons | `all different per group` |
| few students in the evening | minimize a weighted set | `minimize selected` |

## The input

```prolog
slot(1..3).                 % 3 is the evening
evening(3).
room(blue,20). room(green,8).
class(beginners,15). class(advanced,6).
lesson(italian_1,anna,beginners). lesson(spanish_1,bruno,beginners). lesson(german_1,carla,beginners).
lesson(italian_2,anna,advanced). lesson(spanish_2,bruno,advanced).
away(carla,1).
```

## Step 1: a place for every lesson

A place is a room *at a slot*: the pair `(R,S)`. With this choice, "a room hosts one lesson at a time" is the same as "no
place is used twice", which is what a one-to-one assignment says.

`fits/2` has the places each lesson can take. The room and the absences are checked here, so that places that do not fit
are never guessed. This is better than guessing any place and forbidding the wrong ones.

```prolog
lesson(L) :- lesson(L,_,_).
place((R,S)) :- room(R,_), slot(S).
fits(L,(R,S)) :- lesson(L,T,C), class(C,Students), room(R,Seats), Students <= Seats, slot(S), not away(T,S).
__apply_template__("@dumbo/guess one-to-one assignment",
    (left, lesson), (right, place), (allowed, fits), (assign, takes)).
```

In each pair, the first name is the template's and the second is yours. `lesson/1` and `lesson/3` are different
predicates: the template reads `lesson/1`.

## Step 2: one lesson at a time

A lesson keeps both its teacher and its class busy. Put the lesson in two groups, and one application is enough for both
requirements. The names `teacher(T)` and `class(C)` keep the groups apart even if a teacher and a class have the same name.

```prolog
at(L,S) :- takes(L,(_,S)).
busy(L,teacher(T)) :- lesson(L,T,_).
busy(L,class(C)) :- lesson(L,_,C).
__apply_template__("@dumbo/all different per group", (in_group, busy), (assign, at)).
```

## Step 3: the preference

```prolog
late(L) :- at(L,S), evening(S).
students(L,N) :- lesson(L,_,C), class(C,N).
__apply_template__("@dumbo/minimize selected", (selected, late), (weight, students)).
```

Without `weight`, every late lesson would cost 1. To rank two preferences, apply the template twice with different
`level/1`: the higher level counts first.

## Run it

```
$ dumbo-asp expand timetable.asp | clingo -
takes(italian_1,(blue,1)) takes(spanish_1,(blue,3)) takes(german_1,(blue,2)) takes(italian_2,(green,2)) takes(spanish_2,(green,1))
Optimization: 15
OPTIMUM FOUND
```

The beginners have three lessons in three slots, so one of them must be in the evening: 15 students. clingo also prints
`info: atom does not occur in any rule head: level(...)`. It is harmless: `level/1` is an optional input we did not give.

## Test it

Tests are small cases whose answer you know without the program. They are written in the program itself, and
`dumbo-asp test timetable.asp` runs them:

```prolog
__test__("a teacher cannot give two lessons at once").
    :- not at(italian_1,1).
    :- not at(italian_2,1).
    __expect__(unsat).
__end_test__.
```

Anna has two lessons, and there are two rooms. Without step 2, both lessons could be in slot 1, and this test would fail:
it checks that step, and not another one. A test with too many lessons for the rooms would pass with or without step 2.

## Variations

- **A lesson can stay without a place.** `guess one-to-one assignment` gives a place to every lesson. If some can be left
  out, guess the lessons to give first, with [`guess subset`](../reference/sets-and-counting.md#dumboguess-subset), and map
  `left` to them.
- **Lessons of different lengths.** Slots are then not enough: guess start times and use the
  [scheduling templates](../reference/scheduling.md), as `no overlapping tasks`.
- **Balance instead of a total.** To have no teacher much busier than the others, use
  [`minimize the maximum`](../reference/optimization.md#dumbominimize-the-maximum).

## The whole program

<!-- program: timetable.asp -->
```prolog
% The weekly timetable of a small language school. Run: dumbo-asp expand timetable.asp | clingo -

% the input
slot(1..3).                 % 3 is the evening
evening(3).
room(blue,20). room(green,8).
class(beginners,15). class(advanced,6).
lesson(italian_1,anna,beginners). lesson(spanish_1,bruno,beginners). lesson(german_1,carla,beginners).
lesson(italian_2,anna,advanced). lesson(spanish_2,bruno,advanced).
away(carla,1).

% step 1: every lesson gets a place, a room at a slot, and no place is used twice
lesson(L) :- lesson(L,_,_).
place((R,S)) :- room(R,_), slot(S).
fits(L,(R,S)) :- lesson(L,T,C), class(C,Students), room(R,Seats), Students <= Seats, slot(S), not away(T,S).
__apply_template__("@dumbo/guess one-to-one assignment",
    (left, lesson), (right, place), (allowed, fits), (assign, takes)).

% step 2: a teacher gives one lesson at a time, and a class follows one lesson at a time
at(L,S) :- takes(L,(_,S)).
busy(L,teacher(T)) :- lesson(L,T,_).
busy(L,class(C)) :- lesson(L,_,C).
__apply_template__("@dumbo/all different per group", (in_group, busy), (assign, at)).

% step 3: as few students as possible in the evening
late(L) :- at(L,S), evening(S).
students(L,N) :- lesson(L,_,C), class(C,N).
__apply_template__("@dumbo/minimize selected", (selected, late), (weight, students)).

#show takes/2.

__test__("one lesson of the beginners is in the evening").
    __expect_cost__(15).
__end_test__.

__test__("the evening lesson can be any of the three").
    __project__(late).
    __expect_models__(3).
__end_test__.

__test__("the teacher who is away has no lesson then").
    __expect_false__(at(german_1,1)).
__end_test__.

__test__("a teacher cannot give two lessons at once").
    :- not at(italian_1,1).
    :- not at(italian_2,1).
    __expect__(unsat).
__end_test__.
```
