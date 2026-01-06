from organizer.layout_generator import MergeCaption, bbox_distance


def test_distance():
    slave_box = [16, 364, 237, 386]
    master1 = [30, 51, 469, 351]
    master2 = [532, 45, 994, 353]
    merge_caption = MergeCaption()

    ds, dx, dy = bbox_distance(master1, slave_box)
    score1 = merge_caption._bbox_distance_score(master1, slave_box)
    print(f'ds, dx, dy={ds, dx, dy}, score1={score1}')

    ds, dx, dy = bbox_distance(master2, slave_box)
    score2 = merge_caption._bbox_distance_score(master2, slave_box)
    print(f'ds, dx, dy={ds, dx, dy}, score2={score2}')
