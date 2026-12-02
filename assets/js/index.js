// Minimal page scripts for the RealCASSI project page.
// Everything is local; no remote preloading (see docs/design.md).
document.addEventListener('DOMContentLoaded', function () {
  if (window.bulmaCarousel) {
    document.querySelectorAll('.carousel').forEach(function (el) {
      if (el.id) {
        bulmaCarousel.attach('#' + el.id, {
          slidesToScroll: 1,
          slidesToShow: 1,
          loop: true,
          infinite: true,
          autoplay: false
        });
      }
    });
  }
  if (window.bulmaSlider) {
    bulmaSlider.attach();
  }
});