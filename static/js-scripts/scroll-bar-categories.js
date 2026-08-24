function scrollCategories(direction) {
    const list = document.getElementById("category-list");

    list.scrollBy({
        left: direction * 230,
        behavior: "smooth"
    });
}