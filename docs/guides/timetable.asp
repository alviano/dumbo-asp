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
