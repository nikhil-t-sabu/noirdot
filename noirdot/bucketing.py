def assign_tone_buckets(values, bucket_count):
    sorted_vals = sorted(values)
    cuts = [
        sorted_vals[int(len(sorted_vals) * i / bucket_count)]
        for i in range(bucket_count)
    ]

    def bucket(v):
        for i in range(bucket_count - 1):
            if v < cuts[i + 1]:
                return i
        return bucket_count - 1

    return bucket
