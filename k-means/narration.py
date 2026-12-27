"""Speaker notes. Each "(CLICK)" matches one on-click animation step on that slide."""

# (title, target seconds, narration, points to emphasise)
NOTES = [
    ('Title', 35, """
Imagine you have thousands of customers, but you don't know how to divide them into groups. Can a computer automatically find customers who behave in a similar way?

Yes! One of the algorithms that can do this is K-Means Clustering. Today we'll understand it visually, solve a numerical example, and cover your MAKAUT exam questions.

First, what is "clustering"?
""", 'Hook first. Say the customer question slowly, then pause before "Yes!".'),

    ('What is clustering?', 40, """
Here are thirty students. (CLICK) Each dot shows one student's attendance and marks. Nobody has given us any groups.

(CLICK) Now we apply clustering, (CLICK) and three groups appear.

Similar students sit together, different groups stay apart, and we never gave the computer any labels. That is why clustering is called unsupervised learning: there is no teacher with an answer sheet.

So which algorithm can draw these groups? Meet K-Means.
""", 'Unsupervised = no predefined labels. This is a favourite viva question.'),

    ('Introduction to K-Means', 40, """
The name tells the whole story. (CLICK) "K" is the number of groups you want.

(CLICK) "Means" is the ordinary average, which we use to find each group's centre.

(CLICK) And "clustering" is the grouping itself.

(CLICK) Here K is three, so we get three clusters, each with a centre marked by a cross.

Remember, you choose K before the algorithm runs. Ask for three groups and it gives three. It is popular because it is simple and fast.

Let's make the key words crystal clear.
""", 'The user chooses K before running the algorithm.'),

    ('K, cluster and centroid', 45, """
First, K. Here K is three.

(CLICK) Second, a cluster: one group of similar points, like these blue dots.

(CLICK) Third, the centroid: the centre of the cluster.

(CLICK) To find it, add all the x values and divide by the number of points, then do the same for y. Points at x equals two, four and six give a centre at x equals four.

Note this: the centroid need not be a real data point. The exact middle of three friends' houses may be an empty field.

Now let's see how the algorithm works.
""", 'Centroid = mean of coordinates; it need not be an actual data point.'),

    ('The K-Means algorithm', 45, """
This is your long-answer question. There are six steps.

(CLICK) One: select K. (CLICK) Two: place K starting centroids. (CLICK) Three: measure distances from every point to every centroid. (CLICK) Four: give each point to the nearest one. (CLICK) Five: move each centroid to the average of its points. (CLICK) Six: repeat.

(CLICK) Why repeat? Once centres move, some points may be closer to a different one. So we go back to step three until nothing important changes. That is called convergence.

Now watch it happen on real points.
""", 'Write all six steps in order in the exam, and draw the loop.'),

    ('Select K and initialize', 40, """
These points are grey because none belongs to a group yet.

(CLICK) Step one: our eyes suggest three groups, so K is three.

(CLICK) Step two: we drop three starting centroids. They are not in the middle of anything, and that is fine. They are first guesses.

We can choose them randomly, but a bad start can give poor clusters. K-Means plus plus picks starting centres that tend to be far apart. You wouldn't open three shops on the same street.

Now every point chooses its team.
""", 'Random initialization vs K-Means++ (spreads the starting centres apart).'),

    ('Distance and assignment', 50, """
To find the "nearest" centroid we use Euclidean distance, the ordinary straight-line distance.

Take point P. (CLICK) We measure its distance to C1, C2 and C3. (CLICK) The smallest is to C1, so P joins that cluster and takes its colour.

(CLICK) The computer does this for every point, and three coloured groups appear.

Think of college study groups. You join the group whose typical student is closest to you in the features we selected, say attendance and marks.

But the starting centres were only guesses. Let's correct them.
""", "Nearest centroid = the point's cluster."),

    ('Update centroids and repeat', 45, """
On the left, each centre sits off to one side of its group.

(CLICK) So we average the blue points and move the blue centre there, and do the same for orange and purple. The centre follows its members.

(CLICK) Then we calculate distances again, reassign if needed, and update again.

(CLICK) We stop when assignments or centres stop changing, or after a maximum number of rounds. One warning: K-Means settles, but not always on the best answer, so we often run it with several different starts.

Now let's calculate a distance properly.
""", 'Stopping conditions: unchanged assignments, tiny centroid movement, or maximum iterations.'),

    ('Euclidean distance', 45, """
How far is A, at two comma three, from B, at five comma seven?

(CLICK) Horizontally, five minus two is three. (CLICK) Vertically, seven minus three is four. We have a right-angled triangle, so this is just Pythagoras.

(CLICK) Substitute into the formula. (CLICK) Three squared plus four squared. (CLICK) Nine plus sixteen. (CLICK) Root twenty-five. (CLICK) The answer is five.

In the exam, write every line. Steps can earn marks.

Now a complete K-Means problem.
""", 'Show formula, substitution, squares, sum, root. Never skip steps.'),

    ('Complete numerical example', 75, """
We have four points: A at one, one; B at two, one; C at eight, eight; and D at nine, eight. K is two, and we start with C1 at one, one and C2 at eight, eight.

(CLICK) The distances: A sits on C1, so it is zero, against nine point nine to C2. B is one from C1. C sits on C2. D is one from C2, but ten point six from C1.

(CLICK) Take the smaller value in each row. A and B form cluster one; C and D form cluster two.

(CLICK) Now update. One plus two, divided by two, is one point five, and y stays one. Eight plus nine, divided by two, is eight point five, and y stays eight. The centres move into the middle of their pairs.

(CLICK) Check again. Every point is only half a unit from its own centre, so nobody changes cluster. The algorithm has converged.

But how does it measure a "good" answer?
""", 'Converged because assignments stay the same in the next iteration.'),

    ('Objective function and elbow', 60, """
K-Means tries to make one score small: WCSS, the Within-Cluster Sum of Squares.

(CLICK) Read the formula like this: take each point's distance to its own centroid, square it, and add them all. In our example that is four times zero point two five, which is one.

And how do we choose K? (CLICK) Use the Elbow Method: run K-Means for several K values and plot WCSS. It normally keeps falling as K grows, so the lowest value is not the goal.

(CLICK) We look for the bend. It drops from one thousand to five hundred to two hundred, then barely improves, so the elbow is three. These numbers are illustrative, and real data may not show a sharp elbow.

Where is K-Means used?
""", 'J = sum of squared distances to own centroid. The elbow is a guide, not a rule.'),

    ('Real world', 55, """
It is simple, efficient and works well for compact, separate clusters. But you must choose K, the start matters, outliers can drag a centroid away, and odd shapes like rings confuse it. Also scale your features, or income in rupees will overpower age in years.

(CLICK) A shop can group customers by buying habits and send each group different offers.

(CLICK) In images, similar pixel colours are grouped, as with this sky, mountain and field.

(CLICK) In healthcare, researchers can group similar patients for study. That is not a diagnosis.

(CLICK) In geography, grouping locations can help plan delivery hubs.

Let's revise.
""", 'Outliers, choice of K and feature scaling are the key limitations.'),

    ('Summary and exam revision', 45, """
K-Means is unsupervised. It forms K clusters, assigns each point to the nearest centroid, updates the centroids repeatedly, and tries to keep WCSS small.

Remember three formulas: distance, centroid and the objective function.

Pause here to note the MAKAUT questions, and try the numericals yourself.

From thousands of scattered data points to meaningful groups: that is the power of K-Means Clustering. Thank you for watching!
""", 'Pause on this slide for a few seconds so viewers can screenshot it.'),
]


def note_text(i):
    title, secs, body, key = NOTES[i]
    return (f"[Slide {i + 1}: {title} | about {secs} seconds]\n\n{body.strip()}\n\n"
            f"EMPHASISE: {key}")


def write_txt(path):
    total = sum(n[1] for n in NOTES)
    words = sum(len(n[2].replace("(CLICK)", "").split()) for n in NOTES)
    head = ("K-MEANS CLUSTERING - COMPLETE NARRATION\n"
            f"Estimated running time: {total // 60} min {total % 60:02d} s "
            f"(about {words} spoken words, plus pauses for animations)\n"
            "(CLICK) = advance one animation step. Do not read it aloud.\n")
    sep = "\n\n" + "=" * 72 + "\n\n"
    path.write_text(head + sep + sep.join(note_text(i) for i in range(len(NOTES))) + "\n", encoding="utf-8")
    return total, words
