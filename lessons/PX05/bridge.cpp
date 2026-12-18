#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>
#include <pybind11/stl.h>
#include <span>
#include <vector>
namespace py=pybind11;
void validate(const py::array& a) {
    if(!a.dtype().is(py::dtype::of<double>()) || a.ndim()!=1 ||
       !(a.flags()&py::array::c_style) || !a.attr("flags").attr("aligned").cast<bool>())
        throw py::value_error("expected aligned contiguous float64 vector");
}
struct Reader {
    py::array owner;
    explicit Reader(py::array data):owner(std::move(data)) { validate(owner); }
    bool same(const py::array& a) const { return a.is(owner); }
    std::vector<double> values() const {
        validate(owner);
        auto data=std::span(static_cast<const double*>(owner.data()),static_cast<size_t>(owner.size()));
        return {data.begin(),data.end()};
    }
};
PYBIND11_MODULE(course_bridge,m) {
    m.attr("msvc")=_MSC_VER;
    py::class_<Reader>(m,"Reader").def("same",&Reader::same).def("values",&Reader::values);
    m.def("hold",[](py::array x){return Reader(std::move(x));},py::arg("x").noconvert());
    m.def("shift",[](py::array x,double delta){
        validate(x);
        if(!x.writeable()) throw py::value_error("read only");
        for(auto& item:std::span(static_cast<double*>(x.mutable_data()),static_cast<size_t>(x.size())))
            item+=delta;
    },py::arg("x").noconvert(),py::arg("delta"));
}
